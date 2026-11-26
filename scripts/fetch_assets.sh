#!/usr/bin/env bash
# Fetch free CC0 Kenney kits and a Poly Haven 1K HDRI, preserving licenses.
# Usage: ./fetch_assets.sh ./assets [--hdri spruit_sunrise]
# Requires curl and Python 3. No keys, paid APIs, or package installs.
# Existing complete downloads are reused; existing files are never removed.
# Created 2026-10-27 by Codex.
set -euo pipefail
python="${PYTHON_BIN:-python3}"
command -v curl >/dev/null
exec "$python" - "$@" <<'PY'
import argparse
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
from urllib.parse import urljoin, urlparse
import uuid
import zipfile

parser = argparse.ArgumentParser(description='Download CC0 town assets; retain upstream licenses.')
parser.add_argument('output_dir', type=Path)
parser.add_argument('--hdri', default='spruit_sunrise')
args = parser.parse_args()
if not re.fullmatch(r'[a-z0-9_]+', args.hdri):
    parser.error('HDRI ID must contain only lowercase letters, digits and underscores')
root = args.output_dir.expanduser().resolve()
root.mkdir(parents=True, exist_ok=True)

def curl(url, destination=None):
    command = ['curl', '--fail', '--location', '--silent', '--show-error',
               '--proto', '=https', '--proto-redir', '=https',
               '--connect-timeout', '15', '--max-time', '180', '--retry', '2',
               '--user-agent', '3d-director-CC0-fetch/1.0']
    if destination:
        command += ['--output', str(destination)]
    result = subprocess.run(command + [url], check=True, capture_output=True)
    return result.stdout

def download(url, destination):
    if destination.is_file() and destination.stat().st_size:
        print('Reuse:', destination.name, flush=True)
        return
    if destination.exists():
        raise RuntimeError('Existing empty/incomplete file; choose a fresh asset directory')
    temporary = destination.with_name(destination.name + '.' + uuid.uuid4().hex[:8] + '.download')
    curl(url, temporary)
    if not temporary.stat().st_size:
        raise RuntimeError('Empty download; partial file retained')
    temporary.rename(destination)

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []
    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            self.hrefs.extend(value for key, value in attrs if key == 'href' and value)

licenses = ['Asset licenses for 3d-director',
            'CC0 1.0 Universal: https://creativecommons.org/publicdomain/zero/1.0/',
            'Assets may be used, modified and redistributed, including commercially.',
            'Upstream license files remain inside each Kenney kit directory.', '']
for kit in ('city-kit-suburban', 'city-kit-roads'):
    page = 'https://kenney.nl/assets/' + kit
    archive = root / (kit + '.zip')
    folder = root / kit
    marker = folder / '.3d-director-extracted'
    if not marker.is_file():
        if folder.exists():
            raise RuntimeError('Existing unverified kit directory; choose a fresh output directory')
        # Kenney now uses dynamic signed downloads. Reuse a manually downloaded
        # official archive instead of requesting or logging a signed URL.
        if not archive.is_file():
            links = Links()
            links.feed(curl(page).decode('utf-8'))
            candidates = [urljoin(page, href) for href in links.hrefs
                          if '.zip' in href and kit in href]
            candidates = [url for url in candidates if urlparse(url).hostname in ('kenney.nl', 'www.kenney.nl')]
            if not candidates:
                raise RuntimeError('Official ZIP link is not exposed on this page. Download manually from '
                                   + page + ' and save the ZIP as ' + str(archive)
                                   + ', then rerun; or render without --asset-dir.')
            download(candidates[0], archive)
        with zipfile.ZipFile(archive) as z:
            # Validate before writing anything from an archive.
            for item in z.infolist():
                path = PurePosixPath(item.filename)
                if path.is_absolute() or '..' in path.parts or '\\' in item.filename:
                    raise RuntimeError('Unsafe ZIP path')
                if stat.S_ISLNK(item.external_attr >> 16):
                    raise RuntimeError('ZIP symlinks are not accepted')
            if z.testzip() is not None:
                raise RuntimeError('ZIP checksum failed')
            folder.mkdir()
            z.extractall(folder)
        marker.write_text('Official Kenney CC0 archive extracted successfully.\n')
    licenses += [kit + ': ' + page, 'License: CC0 1.0 Universal', '']
    print('Ready:', kit, flush=True)
hdri_dir = root / 'hdri'
hdri_dir.mkdir(exist_ok=True)
filename = args.hdri + '_1k.hdr'
download('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/' + filename, hdri_dir / filename)
licenses += [args.hdri + ': https://polyhaven.com/a/' + args.hdri,
             'License: CC0 1.0 Universal; https://polyhaven.com/license',
             'Attribution is appreciated by the creators but is not required.', '']
notice = root / 'ASSET-LICENSES.txt'
if not notice.exists():
    notice.write_text('\n'.join(licenses), encoding='utf-8')
print('Ready: HDRI and ASSET-LICENSES.txt', flush=True)
PY
