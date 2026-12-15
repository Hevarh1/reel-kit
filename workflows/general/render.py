#!/usr/bin/env python3
"""Build a vertical montage from a JSON edit decision list and optional SRT captions."""
import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from looks import LOOKS, look_filter

# ASS colours are &HAABBGGRR. Each preset changes typography, layout or treatment.
STYLES = {
    'clean':      ('Arial', 62, '&H00FFFFFF', '&H00000000', 1, 3, 1, 2),
    'karaoke':    ('Arial', 66, '&H0000FFFF', '&H00000000', 1, 4, 1, 2),
    'bold':       ('Arial', 76, '&H00FFFFFF', '&H00000000', 1, 6, 2, 2),
    'minimal':    ('Arial', 48, '&H00FFFFFF', '&H00808080', 0, 1, 0, 2),
    'neon':       ('Arial', 66, '&H00FFFF6C', '&H005C0066', 1, 4, 3, 2),
    'editorial':  ('Georgia', 60, '&H00E5F6FF', '&H00202020', 0, 2, 1, 2),
    'typewriter': ('Courier New', 55, '&H00FFFFFF', '&H00000000', 0, 2, 1, 2),
    'boxed':      ('Arial', 60, '&H00FFFFFF', '&HAA171717', 1, 3, 0, 2),
    'pop':        ('Arial', 72, '&H0000FFFF', '&H006000A8', 1, 5, 2, 2),
    'documentary':('Arial', 48, '&H00FFFFFF', '&HAA000000', 0, 3, 0, 2),
    'headline':   ('Arial', 82, '&H00FFFFFF', '&H00000000', 1, 5, 1, 8),
    'pastel':     ('Georgia', 62, '&H00F4D9FF', '&H005B485D', 0, 3, 1, 2),
}

def run(args, **kw):
    subprocess.run(args, check=True, **kw)

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-protocol_whitelist','file,pipe','-show_streams','-show_format','-of','json',str(path)]))

def srt_to_ass(source, destination, style):
    font, size, color, outline, bold, width, shadow, align = STYLES[style]
    box = 3 if style in ('boxed', 'documentary') else 1
    margin_v = 320 if align == 8 else 720
    header = f'''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{size},{color},{color},{outline},{outline},{-1 if bold else 0},0,0,0,100,100,0,0,{box},{width},{shadow},{align},100,240,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    text = source.read_text(encoding='utf-8-sig').replace('\r\n','\n').strip()
    lines = []
    def stamp(value):
        h,m,s,ms = map(int, re.split('[:,.]', value))
        return f'{h}:{m:02}:{s:02}.{ms//10:02}'
    for block in re.split(r'\n\s*\n', text):
        match = re.search(r'(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})[^\n]*\n(.*)', block, re.S)
        if not match:
            raise ValueError('Invalid SRT caption block: ' + block[:80])
        caption = re.sub(r'<[^>]+>', '', match.group(3)).replace('\\','\\\\').replace('{', r'\{').replace('}',r'\}').replace('\n',r'\N')
        lines.append(f'Dialogue: 0,{stamp(match.group(1))},{stamp(match.group(2))},Default,,0,0,0,,{caption}')
    destination.write_text(header+'\n'.join(lines)+'\n', encoding='utf-8')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--style', choices=STYLES, help='Override the manifest caption style')
    parser.add_argument('--look', choices=LOOKS, help='Apply a full reel look')
    args = parser.parse_args()
    manifest = args.manifest.resolve()
    data = json.loads(manifest.read_text(encoding='utf-8'))
    base = manifest.parent
    clips = data.get('clips', [])
    if not clips: parser.error('manifest must contain at least one clip')
    fps = data.get('fps', 30)
    if not isinstance(fps, int) or not 1 <= fps <= 60: parser.error('fps must be an integer from 1 to 60')
    look = args.look or data.get('look')
    if look is not None and look not in LOOKS: parser.error('unknown reel look: ' + str(look))
    style = args.style or data.get('style') or (LOOKS[look]['caption'] if look else 'clean')
    if style not in STYLES: parser.error('unknown style: ' + style)
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'): parser.error('ffmpeg and ffprobe are required')
    output = args.out.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='reelkit-') as td:
        temp = Path(td)
        normalized = []
        for i, clip in enumerate(clips):
            path = (base / clip['src']).resolve()
            info = probe(path)
            start = float(clip.get('start', 0))
            end = float(clip.get('end', info['format']['duration']))
            if start < 0 or end <= start or end > float(info['format']['duration']) + .05:
                raise ValueError(f'Invalid trim for {path}: {start} to {end}')
            duration = end-start
            fit = clip.get('fit', 'cover')
            if fit not in ('cover','contain'): raise ValueError('fit must be cover or contain')
            scale = ('scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920' if fit == 'cover' else 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black')
            if look:
                scale += ',' + look_filter(look, duration)
            has_audio = any(s['codec_type']=='audio' for s in info['streams'])
            target = temp / f'{i:04}.mp4'
            cmd = ['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(start),'-protocol_whitelist','file,pipe','-i',str(path)]
            if not has_audio: cmd += ['-f','lavfi','-i','anullsrc=r=48000:cl=stereo']
            cmd += ['-t',str(duration),'-map','0:v:0','-map', '0:a:0' if has_audio else '1:a:0', '-vf',f'{scale},fps={fps},setsar=1,format=yuv420p', '-af','aresample=48000,apad', '-c:v','libx264','-preset','veryfast','-crf','20','-c:a','aac','-ar','48000','-ac','2',str(target)]
            print(f'Preparing clip {i+1}/{len(clips)}: {path.name}', flush=True)
            run(cmd)
            normalized.append(target)
        concat = temp/'clips.txt'
        concat.write_text(''.join("file '"+str(p)+"'\n" for p in normalized))
        joined = temp/'joined.mp4'
        run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-c','copy',str(joined)])
        cmd = ['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(joined)]
        if data.get('music'):
            music = data['music']
            cmd += ['-stream_loop','-1','-protocol_whitelist','file,pipe','-i',str((base/music['src']).resolve()),'-filter_complex',f"[1:a]volume={float(music.get('volume', .2))}[music];[0:a][music]amix=inputs=2:duration=first:dropout_transition=0[a]",'-map','0:v:0','-map','[a]']
        if data.get('captions'):
            srt_to_ass((base/data['captions']).resolve(), temp/'captions.ass', style)
            # A relative filename in a controlled temporary directory avoids filter-path escaping.
            cmd += ['-vf','ass=captions.ass','-c:v','libx264','-preset','veryfast','-crf','20']
        else: cmd += ['-c:v','copy']
        cmd += ['-c:a','aac','-movflags','+faststart',str(output)]
        run(cmd, cwd=temp)
    print(f'Wrote {output}')

if __name__ == '__main__':
    main()
