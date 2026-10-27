#!/usr/bin/env python3
"""Meshy text -> preview -> refine -> GLB, using only the standard library.

  python3 meshy_generate.py --prompt 'a stylized yellow parcel' --dry-run
  python3 meshy_generate.py --prompt 'a stylized yellow parcel' --output-dir ./parcel

Live mode reads MESHY_API_KEY only from the environment; it never prints or
persists headers, credentials, signed asset URLs, or raw API errors.
Default estimate: 20 preview + 10 refine = 30 credits (2K textures).
Pricing reference: https://docs.meshy.ai/en/api/pricing (2026-10-27).
Live POSTs are never automatically retried: ambiguous failures may be billed.
Task IDs are saved before polling. Use --resume-preview/--resume-refine to
continue those existing jobs without resubmitting them.
Created 2026-10-27 by Codex. Only dry-run was exercised for delivery.
"""

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
import uuid

ENDPOINT = 'https://api.meshy.ai/openapi/v2/text-to-3d'


def api_request(key, method, task_id='', payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = Request(ENDPOINT + ('/' + task_id if task_id else ''), data=data,
                      headers={'Authorization': 'Bearer ' + key,
                               'Content-Type': 'application/json'}, method=method)
    try:
        with urlopen(request, timeout=60) as response:
            return json.load(response)
    except HTTPError as exc:
        # Do not print upstream response bodies or request objects.
        raise RuntimeError('Meshy HTTP %s. No automatic submission retry; inspect existing tasks before resubmitting.' % exc.code) from None
    except (URLError, TimeoutError):
        raise RuntimeError('Meshy connection failed. A submitted task may still exist; inspect it before resubmitting.') from None


def poll(key, task_id, timeout, interval):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        task = api_request(key, 'GET', task_id)
        status = task.get('status')
        if status == 'SUCCEEDED':
            return task
        if status in {'FAILED', 'CANCELED', 'CANCELLED', 'EXPIRED'}:
            raise RuntimeError('Meshy task ended with status ' + status)
        print('Task', task_id, status, str(task.get('progress', 0)) + '%', flush=True)
        time.sleep(min(interval, max(0, deadline - time.monotonic())))
    raise RuntimeError('Polling timed out; task IDs are in task-state.json. Resume instead of submitting again.')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--prompt', required=True)
    parser.add_argument('--model', choices=('meshy-6', 'meshy-6-lite', 'meshy-7.1'), default='meshy-7.1')
    parser.add_argument('--texture-resolution', choices=('2k', '4k', '8k'), default='2k')
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--max-credits', type=int, default=30, help='Estimated ceiling, not a provider-side billing cap')
    parser.add_argument('--timeout', type=int, default=1800, help='Polling deadline for each stage in seconds')
    parser.add_argument('--poll-interval', type=int, default=10)
    parser.add_argument('--resume-preview')
    parser.add_argument('--resume-refine')
    args = parser.parse_args()
    if not args.prompt.strip() or len(args.prompt) > 800:
        parser.error('Prompt must contain 1 to 800 characters')
    if min(args.timeout, args.poll_interval, args.max_credits) <= 0:
        parser.error('Timeout, polling interval and credit ceiling must be positive')
    if args.model == 'meshy-6-lite' and args.texture_resolution != '2k':
        parser.error('meshy-6-lite supports 2k textures in this workflow')
    for task_id in (args.resume_preview, args.resume_refine):
        if task_id:
            try:
                uuid.UUID(task_id)
            except ValueError:
                parser.error('Resume IDs must be UUIDs')
    preview = dict(mode='preview', prompt=args.prompt, ai_model=args.model,
                   target_formats=['glb'])
    refine = dict(mode='refine', preview_task_id=args.resume_preview or '<successful-preview-task-id>',
                  enable_pbr=True, texture_resolution=args.texture_resolution,
                  target_formats=['glb'])
    mesh_cost = 5 if args.model == 'meshy-6-lite' else 20
    texture_cost = 15 if args.texture_resolution == '8k' else 10
    estimate = 0 if args.resume_refine else texture_cost if args.resume_preview else mesh_cost + texture_cost
    print('Estimated NEW charge: %d credits (full workflow: %d preview + %d refine).' %
          (estimate, mesh_cost, texture_cost), flush=True)
    print('Estimate only; confirm current Meshy pricing before live use. Ceiling: %d credits.' % args.max_credits)
    if estimate > args.max_credits:
        parser.error('Estimate exceeds --max-credits; no requests sent')
    if args.dry_run:
        # Exit before reading the environment, creating files or using network.
        print(json.dumps(dict(dry_run=True, network_requests=0, estimated_credits=estimate,
                              requests=[dict(method='POST', url=ENDPOINT, json=preview),
                                        dict(method='GET', url=ENDPOINT + '/<preview-id>', until='SUCCEEDED'),
                                        dict(method='POST', url=ENDPOINT, json=refine),
                                        dict(method='GET', url=ENDPOINT + '/<refine-id>', until='SUCCEEDED'),
                                        dict(method='GET', url='<successful-refine.model_urls.glb>',
                                             authentication='none')]), indent=2))
        return
    key = os.environ.get('MESHY_API_KEY')
    if not key:
        parser.error('Set MESHY_API_KEY in the environment; never pass it as a CLI argument')
    if not args.output_dir:
        parser.error('Live mode requires --output-dir')
    output = args.output_dir.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)
    state_path = output / 'task-state.json'
    if (output / 'model.glb').exists():
        parser.error('model.glb already exists; choose a fresh output directory')
    if state_path.exists() and not (args.resume_preview or args.resume_refine):
        parser.error('Existing tasks found; resume them or choose a fresh output directory')
    state = dict(preview_task_id=args.resume_preview, refine_task_id=args.resume_refine)

    def persist():
        state_path.write_text(json.dumps(state, indent=2) + '\n')

    if not state['refine_task_id']:
        if not state['preview_task_id']:
            state['preview_task_id'] = api_request(key, 'POST', payload=preview)['result']
            persist()
        poll(key, state['preview_task_id'], args.timeout, args.poll_interval)
        refine['preview_task_id'] = state['preview_task_id']
        state['refine_task_id'] = api_request(key, 'POST', payload=refine)['result']
        persist()
    task = poll(key, state['refine_task_id'], args.timeout, args.poll_interval)
    url = task.get('model_urls', {}).get('glb')
    if not url or urlparse(url).scheme != 'https':
        raise RuntimeError('Successful task did not return an HTTPS GLB URL')
    # No Authorization header goes to the asset host.
    part = output / ('model.' + uuid.uuid4().hex[:8] + '.glb.download')
    try:
        with urlopen(Request(url), timeout=120) as response, part.open('xb') as dest:
            shutil.copyfileobj(response, dest)
    except (HTTPError, URLError, TimeoutError):
        raise RuntimeError('GLB download failed; task IDs retained. Resume refine to download again.') from None
    with part.open('rb') as source:
        if source.read(4) != b'glTF':
            raise RuntimeError('Downloaded file is not binary glTF; partial file retained')
    part.rename(output / 'model.glb')
    state['downloaded'] = True
    persist()
    print('Saved model.glb and task-state.json')


if __name__ == '__main__':
    try:
        main()
    except (RuntimeError, OSError, ValueError, KeyError) as exc:
        # Exception messages above are controlled and contain no API secrets.
        if isinstance(exc, (OSError, KeyError, ValueError)):
            print('Generation failed: local I/O or unexpected response format; no automatic retry.', file=sys.stderr)
        else:
            print(str(exc), file=sys.stderr)
        sys.exit(1)
