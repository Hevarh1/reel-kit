"""Animated overview grids so previews are visible directly on GitHub."""
from pathlib import Path
import re
import subprocess

COLUMNS = 4


def slug(group):
    return re.sub(r'[^a-z0-9]+', '-', group.lower()).strip('-')


def length(clip):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(clip)],
                                check=True, capture_output=True, text=True).stdout)


def grid(out, stems, vertical, target, seconds=3):
    """One looping animated WebP of labelled-by-position tiles."""
    width, height = (180, 320) if vertical else (320, 180)
    columns = 6 if vertical else COLUMNS
    inputs, filters, layout = [], [], []
    for index, stem in enumerate(stems):
        clip = out / 'clips' / (stem + '.mp4')
        inputs += ['-stream_loop', '-1', '-i', str(clip)]
        # Start partway in: many clips open on an empty frame.
        filters.append(f'[{index}:v]trim=start={length(clip) * .35:.3f},setpts=PTS-STARTPTS,fps=8,scale={width}:{height}:force_original_aspect_ratio=decrease,'
                       f'pad={width + 6}:{height + 6}:(ow-iw)/2:(oh-ih)/2:0x0b0d12,setpts=PTS-STARTPTS[v{index}]')
        layout.append(f'{(index % columns) * (width + 6)}_{(index // columns) * (height + 6)}')
    labels = ''.join(f'[v{i}]' for i in range(len(stems)))
    stack = (f'{labels}xstack=inputs={len(stems)}:layout={"|".join(layout)}:fill=0x0b0d12[out]' if len(stems) > 1
             else '[v0]null[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(filters + [stack]), '-map', '[out]',
                    '-t', str(seconds), '-loop', '0', '-c:v', 'libwebp', '-quality', '55', '-compression_level', '4', str(target)], check=True)


def sheets(out, data, per_sheet=24):
    """Write docs/gallery/sheets/*.webp and CATALOG.md listing every choice under its sheet."""
    folder = out / 'sheets'
    folder.mkdir(exist_ok=True)
    for old in folder.glob('*.webp'):
        old.unlink()
    lines = ['# Choose an animation or style', '',
             'Each grid reads left to right, top to bottom, in the same order as the ids listed under it. '
             'For search, real-speed hover previews and one-click picks, use the '
             '[online gallery](https://hevarh1.github.io/reel-kit/) or open [index.html](index.html) locally.', '']
    for group in dict.fromkeys(entry['group'] for entry in data):
        entries = [entry for entry in data if entry['group'] == group]
        lines += ['## ' + group, '']
        shown = [e for e in entries if e['preview']]
        for page, start in enumerate(range(0, len(shown), per_sheet), 1):
            chunk = shown[start:start + per_sheet]
            name = f'{slug(group)}-{page}.webp'
            grid(out, [e['preview'] for e in chunk], chunk[0]['vertical'], folder / name)
            lines += [f'![{group} previews, part {page}](sheets/{name})', '', '| # | id | What it does |', '|---|---|---|']
            lines += [f"| {n} | [`{e['id']}`](clips/{e['preview']}.mp4) | {e['summary'].replace('|', '/')} |" for n, e in enumerate(chunk, 1)]
            lines.append('')
        rest = [e for e in entries if not e['preview']]
        if rest:
            lines += ['| id | What it does |', '|---|---|'] + [f"| `{e['id']}` | {e['summary']} |" for e in rest] + ['']
    (out / 'CATALOG.md').write_text('\n'.join(lines), encoding='utf-8')
