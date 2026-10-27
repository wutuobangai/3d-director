"""Label real rendered frames without Pillow or FFmpeg's optional drawtext.

2026-10-27: shot endpoints and event-adjacent frames supplement the overview.
Each page is 4x3; labels and letterboxing are sheet-only, never movie content.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess


# Original 5x7 bitmap glyphs for the compact S/F/time evidence label.
GLYPHS = dict(zip('0123456789SF:. -', (
    '01110/10001/10011/10101/11001/10001/01110',
    '00100/01100/00100/00100/00100/00100/01110',
    '01110/10001/00001/00010/00100/01000/11111',
    '11110/00001/00001/01110/00001/00001/11110',
    '00010/00110/01010/10010/11111/00010/00010',
    '11111/10000/10000/11110/00001/00001/11110',
    '01110/10000/10000/11110/10001/10001/01110',
    '11111/00001/00010/00100/01000/01000/01000',
    '01110/10001/10001/01110/10001/10001/01110',
    '01110/10001/10001/01111/00001/00001/01110',
    '01111/10000/10000/01110/00001/00001/11110',
    '11111/10000/10000/11110/10000/10000/10000',
    '00000/00100/00100/00000/00100/00100/00000',
    '00000/00000/00000/00000/00000/00100/00100',
    '00000/00000/00000/00000/00000/00000/00000',
    '00000/00000/00000/11111/00000/00000/00000',
)))


def write_label(pixels, width, x, y, label):
    for char in label:
        rows = GLYPHS.get(char, GLYPHS[' ']).split('/')
        for row, cells in enumerate(rows):
            for col, value in enumerate(cells):
                if value == '1':
                    for dy in range(3):
                        offset = ((y + row * 3 + dy) * width + x + col * 3) * 3
                        pixels[offset:offset + 9] = bytes((236, 242, 248)) * 3
        x += 18


def create_sheets(args):
    ffmpeg = os.environ.get('FFMPEG_BIN', 'ffmpeg')
    meta = json.loads(Path(args.timing).read_text())
    fps = meta['fps']
    first, last = args.first, args.last or meta['frames']
    shots = meta.get('shots') or [dict(id='S01', first=1, last=meta['frames'])]
    events = list(meta.get('events', [])) + [s['first'] for s in shots[1:]]
    overview = {round(first + (last - first) * i / 11) for i in range(12)}
    required = set()
    for shot in shots:
        a, b = max(first, shot['first']), min(last, shot['last'])
        if a <= b:
            required.update((a, (a + b) // 2, b))
    for event in events:
        required.update(f for f in (event - 1, event, event + 1) if first <= f <= last)
    # Page 1 retains a chronological overview. Additional pages carry every
    # missing shot/event pose, with exact source indices in the map.
    pages = [sorted(overview)]
    extra = sorted(required - overview)
    pages.extend(extra[i:i + 12] for i in range(0, len(extra), 12))
    if args.every_frame:
        pages = [list(range(i, min(i + 12, last + 1))) for i in range(first, last + 1, 12)]
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    paths = [output / (args.name + ('' if i == 0 else '-%02d' % (i + 1)) + '.jpg')
             for i in range(len(pages))]
    mapfile = output / (args.name + '-map.json')
    if any(p.exists() for p in paths + [mapfile]):
        raise ValueError('Contact sheet exists; choose a fresh name or directory')
    entries = []
    for path, indices in zip(paths, pages):
        width, height = 1920, 918  # each tile = 480x270 picture + 36 label
        canvas = bytearray(bytes((16, 23, 32)) * (width * height))
        tiles = []
        for i, frame in enumerate(indices):
            source = Path(args.frames_dir) / (args.pattern % frame)
            raw = subprocess.run([ffmpeg, '-v', 'error', '-i', str(source), '-vf',
                                  'scale=480:270:force_original_aspect_ratio=decrease,'
                                  'pad=480:270:(ow-iw)/2:(oh-ih)/2,setsar=1',
                                  '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'],
                                 check=True, stdout=subprocess.PIPE).stdout
            if len(raw) != 480 * 270 * 3:
                raise ValueError('Incomplete real frame: ' + source.name)
            x, y = (i % 4) * 480, (i // 4) * 306
            for row in range(270):
                dest = ((y + 36 + row) * width + x) * 3
                canvas[dest:dest + 1440] = raw[row * 1440:(row + 1) * 1440]
            shot = next((s['id'] for s in shots if s['first'] <= frame <= s['last']), 'S00')
            seconds = (frame - 1) / fps
            write_label(canvas, width, x + 12, y + 7, f'{shot} F{frame:04d} {seconds:06.2f}S')
            tiles.append(dict(shot=shot, frame=frame, seconds=round(seconds, 6)))
        subprocess.run([ffmpeg, '-v', 'error', '-n', '-f', 'rawvideo', '-pixel_format',
                        'rgb24', '-video_size', f'{width}x{height}', '-i', 'pipe:0',
                        '-frames:v', '1', '-q:v', '2', '-update', '1', str(path)],
                       input=canvas, check=True)
        entries.append(dict(file=path.name, tiles=tiles))
    mapfile.write_text(json.dumps(dict(fps=fps, pages=entries,
                       padding='Each 480x270 picture is letterboxed as needed; 36px header is sheet-only.'),
                       indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--timing', required=True)
    parser.add_argument('--frames-dir', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--pattern', default='frame_%04d.png')
    parser.add_argument('--first', type=int, default=1)
    parser.add_argument('--last', type=int)
    parser.add_argument('--name', default='contact-sheet')
    parser.add_argument('--every-frame', action='store_true')
    create_sheets(parser.parse_args())
