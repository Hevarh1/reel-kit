"""Render isolated animated visual beats and composite them over an existing local reel."""
import html
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPHICS = ROOT / 'graphics'
FILES = ('scene.html', 'themes.js', 'lib.js', 'overlays.js', 'visual-beats.js', 'finish.js', 'render.py', '_browser.py')


def run(args, cwd=None, timeout=3600):
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError((result.stderr or result.stdout)[-4000:])


def render_animated(python, video: Path, output: Path, beats: list[dict], fps: int, directory: Path):
    scene = directory / 'scene'
    scene.mkdir()
    (scene / 'work').mkdir()
    for name in FILES:
        shutil.copy2(GRAPHICS / name, scene / name)
    if (GRAPHICS / 'node_modules').exists():
        (scene / 'node_modules').symlink_to(GRAPHICS / 'node_modules', target_is_directory=True)
    (scene / 'work' / 'words.js').write_text('const CHUNKS=[];\n', encoding='utf-8')
    (scene / 'config.js').write_text("const TEXT={dir:'ltr',font:\"'Inter',sans-serif\"}; const THEME='night'; const PALETTE=null; const HALF=[]; const TK=[]; const ZOOMS=[]; const CUTS=[]; const CAP_Y={normal:1330,split:800,low:1450,takeover:1400};\n", encoding='utf-8')
    calls=[]
    for beat in beats:
        safe=dict(beat)
        for key in ('title','subtitle'):
            safe[key]=html.escape(safe.get(key) or '', quote=True)
        # JSON is data inside a JS call; escape '<' to prevent script interpretation.
        payload=json.dumps(safe, ensure_ascii=True).replace('<', '\\u003c')
        calls.append('visualBeat('+payload+');')
    (scene / 'timeline.js').write_text('\n'.join(calls)+'\n', encoding='utf-8')
    result=subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','json',str(video)],capture_output=True,text=True,check=True)
    frames=int(json.loads(result.stdout)['streams'][0]['nb_read_frames'])
    if frames < 1:
        raise ValueError('The reel contains no video frames.')
    # A fixed hour stopped long or 60 fps reels on a slow or busy machine and threw the finished frames away.
    # Allow two seconds per frame instead (a busy laptop measured about a quarter of a second), never under an hour.
    limit=max(3600, frames*2)
    run([python,str(scene/'render.py'),'0',str(frames),'overlay','--fps',str(fps),'--dur',str(frames/fps)], timeout=limit)
    rgb=scene/'work/overlay_rgb.mp4'
    alpha=scene/'work/overlay_a.mp4'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(video),'-i',str(rgb),'-i',str(alpha),'-filter_complex','[0:v]setpts=PTS-STARTPTS[base];[1:v]setpts=PTS-STARTPTS[rgb];[2:v]setpts=PTS-STARTPTS,format=gray[a];[rgb][a]alphamerge[over];[base][over]overlay=eof_action=pass:repeatlast=0:format=auto,format=yuv420p[v]', '-map','[v]','-map','0:a?', '-c:v','libx264','-preset','veryfast','-crf','20','-c:a','copy','-movflags','+faststart',str(output)], timeout=limit)
