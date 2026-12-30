#!/usr/bin/env python3
"""Render a preview of every Reel Kit animation and style into docs/gallery/.

    .venv-motion/bin/python workflows/motion/gallery/build.py
    .venv-motion/bin/python workflows/motion/gallery/build.py --only footage --force

Needs Node, FFmpeg, Google Chrome, graphics/node_modules and the motion environment.
The work folder is disposable; only docs/gallery/ is meant to be committed.
"""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
MOTION = HERE.parent
ROOT = MOTION.parents[1]
sys.path.insert(0, str(MOTION))
sys.path.insert(0, str(ROOT / 'workflows/general'))

import library  # noqa: E402
from render_slot import PREVIEW, concurrency, one_render  # noqa: E402

FPS = 30
SIZE = 480  # preview width for 16:9 clips; vertical clips use height 480
STAGES = ('remotion', 'studio', 'footage', 'site')


def run(args, cwd=None, **kw):
    result = subprocess.run([str(a) for a in args], cwd=cwd, capture_output=True, text=True, **kw)
    if result.returncode:
        raise RuntimeError(' '.join(map(str, args[:6])) + '\n' + (result.stderr or result.stdout)[-4000:])
    return result.stdout


def encode(source, clip, *, start=None, seconds=None, filters=None):
    """Write a small looping clip and its poster frame."""
    cut = (['-ss', f'{start:.4f}'] if start is not None else []) + ['-i', source] + (['-t', f'{seconds:.4f}'] if seconds else [])
    run(['ffmpeg', '-v', 'error', '-y', *cut, *(['-vf', filters] if filters else []), '-an', '-r', FPS, '-c:v', 'libx264',
         '-preset', 'slow', '-crf', '30', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', clip])
    length = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clip]))
    poster = clip.parent.parent / 'posters' / (clip.stem + '.jpg')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{length * .62:.3f}', '-i', clip, '-frames:v', '1', '-q:v', '5', poster])


def pipe_frames(frames, clip, width, height):
    """Encode RGB arrays into a clip."""
    raw = clip.with_suffix('.raw.mp4')
    process = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{width}x{height}',
                                '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', str(raw)],
                               stdin=subprocess.PIPE)
    for frame in frames:
        process.stdin.write(frame.tobytes())
    process.stdin.close()
    if process.wait():
        raise RuntimeError('Encoding failed: ' + str(clip))
    encode(raw, clip)
    raw.unlink()


# ---------------------------------------------------------------- Remotion

def project(work, node_modules):
    """Create (once) a Remotion project holding the library reels and our preview compositions."""
    from remotion_project import create
    folder = work / 'project'
    if not folder.exists():
        create(folder, 'Gallery previews', width=1920, height=1080, language='en')
    adapter = folder / 'src/reel-kit'
    for name in ('atlas', 'signals'):
        shutil.copytree(MOTION / 'recipes' / name, adapter / name, dirs_exist_ok=True)
    for name in ('ActiveScene.tsx', 'SceneFrame.tsx', 'CinematicSequence.tsx', 'MorphSurface.ts'):
        shutil.copy2(MOTION / 'recipes' / name, adapter / name)
    previews = folder / 'src/gallery'
    previews.mkdir(exist_ok=True)
    shutil.copy2(HERE / 'Previews.tsx', previews / 'Previews.tsx')
    treatments = [{'key': key, **{k: value[k] for k in ('name', 'palette')}} for key, value in library.TREATMENTS.items()]
    (previews / 'treatments.json').write_text(json.dumps(treatments))
    root = folder / 'src/Root.tsx'
    code = root.read_text()
    if 'previews()' not in code:
        code = code.replace("import { FILMS } from './films';", "import { FILMS } from './films';\nimport { previews } from './gallery/Previews';")
        root.write_text(code.replace('\n  </>', '\n    {previews()}\n  </>'))
    modules = folder / 'node_modules'
    if not modules.exists():
        if node_modules:
            modules.symlink_to(Path(node_modules).resolve(), target_is_directory=True)
        else:
            run(['npm', 'install', '--no-audit', '--no-fund'], cwd=folder)
    run(['npx', 'tsc', '--noEmit'], cwd=folder)
    return folder


def render(folder, work, composition, scale, force):
    out = work / 'renders' / (composition + '.mp4')
    if out.exists() and not force:
        return out
    print('render', composition, flush=True)
    with one_render() as slot:
        run(['npx', 'remotion', 'render', 'src/index.ts', composition, out, f'--scale={scale}', '--crf=16', '--gl=angle',
             f'--concurrency={concurrency(PREVIEW)}', '--overwrite', '--muted'], cwd=folder, timeout=3600, **slot)
    return out


def preview_ids():
    recipes = [e['name'] for e in library.atlas_entries() + library.signal_entries()]
    return (recipes + ['text-' + m for m in ('rise', 'focus', 'reveal', 'scale')]
            + ['active-' + k for k in ('assembly', 'flow', 'terrain', 'network')]
            + ['SceneFrame', 'MorphSurface', 'CinematicSequence', 'CinematicWorld']
            + ['style-' + key for key in library.TREATMENTS])


def stage_remotion(out, work, node_modules, force, match):
    folder = project(work, node_modules)
    entries = [e for e in library.catalog_entries() if e.get('reel') and match(e['name'])]
    for film in sorted({e['reel']['film'] for e in entries}):
        reel = render(folder, work, film, .25, force)
        for e in (e for e in entries if e['reel']['film'] == film):
            clip = out / 'clips' / (e['name'] + '.mp4')
            if force or not clip.exists():
                encode(reel, clip, start=e['reel']['from'] / FPS, seconds=(e['reel']['to'] - e['reel']['from'] + 1) / FPS)
    for name in filter(match, preview_ids()):
        clip = out / 'clips' / (name + '.mp4')
        if force or not clip.exists():
            encode(render(folder, work, 'pv-' + name, .25, force), clip)
    render(folder, work, 'pv-sample', 1, force)


# ---------------------------------------------------------------- Studio

def studio_previews():
    """Yield (name, width, height, seconds, frame(t) -> RGB) for every animated Studio technique."""
    import numpy as np
    import studio
    import motion_text
    cv, np, sk, st, fx, lettering = studio.load_engine()
    import kinetic
    import motion
    import rhythm
    W, H = 480, 270
    inter, vazir = studio.FONT, studio.KURDISH_FONT

    def surface(draw, background=0xFF10131D):
        s = sk.Surface(W, H)
        c = s.getCanvas()
        c.clear(background)
        draw(c)
        return s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)[:, :, :3]

    def paint(color=0xFFF1F6F5):
        return sk.Paint(AntiAlias=True, Color=color)

    def placed(text, size=64, font=inter, x=W / 2, y=H / 2 + 20):
        language = 'ckb' if font == vazir else 'en'
        axes = {'wght': 700}
        return motion_text.shape(font, text, axes=axes, language=language).place(size, x, y, align=.5, center_ink=True)

    def ease(x):
        x = min(1, max(0, x))
        return x * x * (3 - 2 * x)

    def pingpong(t, seconds, hold=.35):
        return ease((t - hold) / (seconds - 2 * hold))

    def scene(word, background, ink, kurdish):
        return {'duration': 1.2, 'background': background, 'ink': ink, 'elements': [
            {'type': 'rect', 'x': 40, 'y': 40, 'width': 70, 'height': 10, 'radius': 5, 'fill': ink},
            {'type': 'text', 'text': word, 'x': 240, 'y': 135, 'size': 74, 'fill': ink, 'weight': 700},
            {'type': 'text', 'text': kurdish, 'x': 240, 'y': 205, 'size': 34, 'fill': ink, 'font': 'vazirmatn', 'language': 'ckb'}]}

    for transition in studio.TRANSITIONS:
        second = scene('After.', '#100e37', '#a4ffe0', 'دواتر')
        second.update(transition=transition, transition_seconds=.8)
        plan = {'version': 1, 'width': W, 'height': H, 'fps': FPS,
                'scenes': [scene('Before.', '#f7f5ef', '#154cf7', 'پێشتر'), second]}
        frame, _ = studio.build(plan, ROOT)
        yield 'studio-' + transition, W, H, 1.8, lambda t, f=frame: f(.6 + t, round((.6 + t) * FPS))

    old, new = placed('Ideas move', 68), placed('Ideas grow', 68)
    shared = kinetic.SharedText(old, new, 'Ideas')
    yield 'studio-SharedText', W, H, 2.0, lambda t: surface(lambda c: shared.draw(c, pingpong(t, 2.0), paint(), accent=paint(0xFFA4FFE0)))

    phrase = kinetic.Phrase(placed('one word at a time', 46))
    onsets = [.15 + i * .3 for i in range(len(phrase.parts))]

    def words(c, t):
        for word in phrase.at(t, onsets, duration=.45):
            word.draw(c, 0xFFF1F6F5, lift=30, blur=5, accent=0xFFA4FFE0, mask=True)
    yield 'studio-WordMotion', W, H, 2.4, lambda t: surface(lambda c: words(c, t))

    masks = []
    for run_ in (placed('before', 100), placed('after', 110)):
        rgba = surface(lambda c, r=run_: c.drawPath(r.path, paint(0xFFFFFFFF)), 0xFF000000)
        masks.append(rgba[:, :, 0].astype('float32') / 255)
    ground = np.array([16, 19, 29], np.float32)
    ink = np.array([164, 255, 224], np.float32)
    flow = kinetic.InkFlow(*masks)

    def inked(mask):
        return (ground + (ink - ground) * np.clip(mask, 0, 1)[:, :, None]).astype('uint8')
    yield 'studio-InkFlow', W, H, 2.0, lambda t: inked(flow.at(pingpong(t, 2.0)))

    plates = [surface(lambda c: c.drawPath(placed(word, 100).path, paint(color)), ground_)
              for word, color, ground_ in (('pixel', 0xFF154CF7, 0xFFF7F5EF), ('pass', 0xFFA4FFE0, 0xFF100E37))]
    passer = kinetic.PixelPass(plates[0], plates[1], np.tile(np.linspace(0, 1, W), (H, 1)), cell=12)
    yield 'studio-PixelPass', W, H, 2.0, lambda t: passer.at(pingpong(t, 2.0))

    contour = motion.contour([(150, 45), (330, 45), (330, 225), (150, 225)], [(240, 30), (355, 135), (240, 240), (125, 135)])

    def shape_path(c, t):
        points = contour.at(pingpong(t, 2.0))
        path = sk.Path()
        path.moveTo(*map(float, points[0]))
        for point in points[1:]:
            path.lineTo(*map(float, point))
        path.close()
        c.drawPath(path, paint(0xFFA4FFE0))
    yield 'studio-ContourMotion', W, H, 2.0, lambda t: surface(lambda c: shape_path(c, t))

    stroke = [(i / 30, 60 + i * 12.0, 135 + 62 * float(np.sin(i / 4.6)), 9 + 9 * float(np.sin(i / 30 * np.pi))) for i in range(31)]
    stamp = motion.imprint([stroke], (W, H))

    def brushed(t):
        fill, shine = stamp.at(t * .65, develop=.08, wet=.35)
        base = np.array([250, 249, 246], np.float32) + (np.array([21, 76, 247]) - [250, 249, 246]) * fill[:, :, None]
        return np.clip(base + shine[:, :, None] * 80, 0, 255).astype('uint8')
    yield 'studio-Imprint', W, H, 2.0, brushed

    def camera(c, t):
        k = pingpong(t, 2.4)
        pose = st.Pose.match((330, 90), (390, 90), (330 - 70 * k, 90 - 10 * k), (390 + 30 * k, 90 - 10 * k))
        c.save()
        c.translate(pose.x, pose.y)
        c.rotate(float(np.degrees(pose.angle)))
        c.scale(pose.scale, pose.scale)
        for column in range(5):
            for row in range(3):
                c.drawRoundRect(sk.Rect.MakeXYWH(30 + column * 90, 45 + row * 70, 72, 52), 10, 10, paint(0xFF2A3350))
        c.drawRoundRect(sk.Rect.MakeXYWH(300, 70, 120, 40), 20, 20, paint(0xFFA4FFE0))
        c.restore()
    yield 'studio-CameraRegistration', W, H, 2.4, lambda t: surface(lambda c: camera(c, t))

    rate = 48000
    time = np.arange(rate * 3) / rate
    beat = (np.sin(2 * np.pi * 220 * time) * .5 * np.exp(-((time % .5) * 9))).astype('float32')
    pressure = rhythm.pressure(beat, (100, 500))

    def bars(c, t):
        level = float(np.clip(pressure.at(t), 0, 1))
        for i in range(13):
            tall = 24 + 190 * float(np.clip(pressure.at(max(0, t - abs(i - 6) * .035)), 0, 1)) * (1 - abs(i - 6) / 11)
            c.drawRoundRect(sk.Rect.MakeXYWH(58 + i * 28, H / 2 - tall / 2, 18, tall), 9, 9, paint(0xFFA4FFE0))
        c.drawCircle(W / 2, 236, 6 + 14 * level, paint(0xFFF26B3A))
    yield 'studio-SoundDrivenMotion', W, H, 2.0, lambda t: surface(lambda c: bars(c, t))

    import importlib.util
    spec = importlib.util.spec_from_file_location('reel_loop', ROOT / 'vendor/cinetic/examples/loop/artwork.py')
    loop = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loop)
    yield 'studio-RecordLoop', W, H, 3.6, lambda t: loop.frame('Bloom', t, width=W)


def stage_studio(out, work, force, match):
    for name, width, height, seconds, frame in studio_previews():
        clip = out / 'clips' / (name + '.mp4')
        if match(name) and (force or not clip.exists()):
            print('studio', name, flush=True)
            pipe_frames((frame(i / FPS) for i in range(round(seconds * FPS))), clip, width, height)


# ---------------------------------------------------------------- footage styling

SRT = '1\n00:00:00,200 --> 00:00:02,000\nYour words, styled\n\n2\n00:00:02,100 --> 00:00:03,900\nجوان و ڕوون\n'
BEAT_COPY = {'title': 'Big idea', 'subtitle': 'Make it easy to see'}


def sample_video(work):
    source = work / 'renders/pv-sample.mp4'
    if not source.exists():
        raise SystemExit('Run the remotion stage first; it renders the sample footage.')
    return source


def overlay_theme(work, theme, clip, sample):
    scene = work / 'themes' / theme
    if scene.exists():
        shutil.rmtree(scene)
    (scene / 'work').mkdir(parents=True)
    from mcp_server.animated import FILES, GRAPHICS
    for name in FILES:
        shutil.copy2(GRAPHICS / name, scene / name)
    (scene / 'node_modules').symlink_to(GRAPHICS / 'node_modules', target_is_directory=True)
    chunks = [{'t0': .1, 'end': 3.9, 'hero': False, 'words': [{'w': w, 't0': .1 + i * .3, 't': .1 + i * .3} for i, w in enumerate(['Style', 'your', 'captions'])]}]
    (scene / 'work/words.js').write_text('const CHUNKS=' + json.dumps(chunks) + ';\n')
    (scene / 'config.js').write_text("const TEXT={dir:'ltr',font:\"'Inter',sans-serif\"}; const THEME='" + theme + "'; const PALETTE=null; const HALF=[]; const TK=[]; "
                                     "const ZOOMS=[]; const CUTS=[]; const CAP_Y={normal:1500,split:800,low:1550,takeover:1400};\n")
    (scene / 'timeline.js').write_text(
        "ribbon(250,.1,4,{sp:.9,w:12,amp:34});\n"
        "overlayCard({a:.3,b:4,x:110,y:420,width:860,eyebrow:'" + theme.upper() + " THEME',title:'One clear idea',body:'Cards, captions and colour'});\n"
        "word('New','R',950,.9,4);\n"
        "bigWord('100%',1.3,4,{y:1180});\n")
    run([sys.executable, scene / 'render.py', '0', str(4 * FPS), 'overlay', '--fps', str(FPS), '--dur', '4'])
    encode_overlay(sample, scene / 'work/overlay_rgb.mp4', scene / 'work/overlay_a.mp4', clip)
    shutil.rmtree(scene)


def encode_overlay(sample, rgb, alpha, clip):
    mixed = clip.with_suffix('.raw.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', sample, '-i', rgb, '-i', alpha, '-filter_complex',
         '[2:v]format=gray[a];[1:v][a]alphamerge[over];[0:v][over]overlay=format=auto,format=yuv420p[v]', '-map', '[v]', '-t', '4', '-crf', '16', mixed])
    encode(mixed, clip, filters=f'scale=-2:{SIZE}')
    mixed.unlink()


def theme_names():
    code = (ROOT / 'graphics/themes.js').read_text()
    return ['flow', 'night', 'punch'] + re.findall(r'^ (\w+):overlayTheme', code, re.M)


def beat_names():
    code = (ROOT / 'graphics/visual-beats.js').read_text()
    return re.findall(r"'(\w+)'", re.search(r'VISUAL_BEATS=\[(.*?)\]', code).group(1))


def stage_footage(out, work, force, match):
    sys.path.insert(0, str(ROOT))
    from looks import LOOKS, look_filter
    from render import STYLES, srt_to_ass
    sample = sample_video(work)

    def wanted(name):
        clip = out / 'clips' / (name + '.mp4')
        if match(name) and (force or not clip.exists()):
            print('footage', name, flush=True)
            return clip

    for name in LOOKS:
        if clip := wanted('look-' + name):
            encode(sample, clip, filters=look_filter(name, 4) + f',scale=-2:{SIZE}')
    srt = work / 'captions.srt'
    srt.write_text(SRT, encoding='utf-8')
    for name in STYLES:
        if clip := wanted('caption-' + name):
            ass = work / (name + '.ass')
            srt_to_ass(srt, ass, name)
            # Zoom into the caption band so the type styles can be compared.
            top = 65 if STYLES[name][-1] == 8 else 865
            encode(sample, clip, filters=f'ass={ass},crop=800:600:70:{top},scale=-2:{SIZE}')
    from mcp_server.animated import render_animated
    for name in beat_names():
        if clip := wanted('beat-' + name):
            directory = work / 'beats' / name
            if directory.exists():
                shutil.rmtree(directory)
            directory.mkdir(parents=True)
            composed = directory / 'out.mp4'
            render_animated(sys.executable, sample, composed, [{'kind': name, 'a': .25, 'b': 3.8, **BEAT_COPY}], FPS, directory)
            encode(composed, clip, filters=f'scale=-2:{SIZE}')
            shutil.rmtree(directory)
    for name in theme_names():
        if clip := wanted('theme-' + name):
            overlay_theme(work, name, clip, sample)


# ---------------------------------------------------------------- site

def stage_site(out):
    from items import items
    data = items()
    missing = [i['id'] for i in data if i['preview'] and not (out / 'clips' / (i['preview'] + '.mp4')).exists()]
    used = {i['preview'] for i in data if i['preview']}
    for folder in ('clips', 'posters'):
        for path in (out / folder).iterdir():
            if path.stem not in used:
                path.unlink()
    (out / 'data.js').write_text('window.GALLERY=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n', encoding='utf-8')
    shutil.copy2(HERE / 'index.html', out / 'index.html')
    from sheets import sheets
    sheets(out, data)
    print(f'{len(data)} choices, {len(used) - len(missing)} previews, missing: {missing or "none"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--out', type=Path, default=ROOT / 'docs/gallery')
    parser.add_argument('--work', type=Path, default=ROOT / 'work/gallery')
    parser.add_argument('--node-modules', help='Reuse an installed node_modules instead of running npm install')
    parser.add_argument('--only', choices=STAGES, action='append', help='Run selected stages (repeatable)')
    parser.add_argument('--match', default='', help='Only render previews whose name matches this regular expression')
    parser.add_argument('--force', action='store_true', help='Render again even when a preview exists')
    args = parser.parse_args()
    out, work = args.out.resolve(), args.work.resolve()
    for folder in (out / 'clips', out / 'posters', work / 'renders'):
        folder.mkdir(parents=True, exist_ok=True)
    stages = args.only or STAGES
    match = re.compile(args.match).search
    if 'remotion' in stages:
        stage_remotion(out, work, args.node_modules, args.force, match)
    if 'studio' in stages:
        stage_studio(out, work, args.force, match)
    if 'footage' in stages:
        stage_footage(out, work, args.force, match)
    if 'site' in stages:
        stage_site(out)


if __name__ == '__main__':
    main()
