"""Create an optional full-library Remotion project, with bilingual text adapters."""
import json
import hashlib
from pathlib import Path
import shutil
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
KIT=ROOT/'vendor/cinetic/skills/cinetic/kit'


def create(folder,brief,*,width=1080,height=1920,language='auto'):
    from library import brief_packet
    packet=brief_packet(brief,language)
    if folder.exists():raise FileExistsError('Choose a new project folder.')
    if not folder.parent.is_dir():raise ValueError('Project parent directory must exist.')
    # The bundled scaffold is trusted source, not user-provided code. No network/install here.
    subprocess.run(['node',str(KIT/'scripts/new-film.mjs'),str(folder),'--no-install'],check=True,capture_output=True,text=True,timeout=60)
    adapter=folder/'src/reel-kit';adapter.mkdir()
    shutil.copy2(HERE/'ReelText.tsx',adapter/'ReelText.tsx')
    shutil.copy2(HERE/'recipes/CinematicWorld.tsx',adapter/'CinematicWorld.tsx')
    for name in ('ActiveScene.tsx','SceneFrame.tsx','CinematicSequence.tsx','MorphSurface.ts'):
        shutil.copy2(HERE/'recipes'/name,adapter/name)
    for name in ('atlas','signals'):shutil.copytree(HERE/'recipes'/name,adapter/name)
    shutil.copy2(HERE/'recipes/cinematic.md',folder/'CINEMATIC.md')
    shutil.copy2(HERE/'recipes/living-cinema.md',folder/'LIVING-CINEMA.md')
    shutil.copy2(HERE/'recipes/brand-direction.md',folder/'BRAND-DIRECTION.md')
    from brand_direction import draft
    (folder/'brand-plan.json').write_text(json.dumps(draft(brief,packet['language']),ensure_ascii=False,indent=2)+'\n')
    tsconfig=folder/'tsconfig.json'
    config=json.loads(tsconfig.read_text())
    libs=config['compilerOptions'].setdefault('lib',[])
    if 'DOM.Iterable' not in libs:libs.append('DOM.Iterable')
    tsconfig.write_text(json.dumps(config,indent=2)+'\n')
    fonts=folder/'public/reel-kit/fonts';fonts.mkdir(parents=True)
    for name in ('Inter.ttf','OFL.txt','Vazirmatn.ttf','Vazirmatn-OFL.txt'):
        shutil.copy2(HERE/'fonts'/name,fonts/name)
    registry=folder/'src/films.ts'
    registry.write_text(registry.read_text().replace('main: { component: Film, duration, fps: 30 }',f'main: {{ component: Film, duration, fps: 60, width: {width}, height: {height} }}'))
    (folder/'BRIEF.md').write_text('# Film brief\n\n'+brief.strip()+'\n',encoding='utf-8')
    (folder/'direction.json').write_text(json.dumps(packet,indent=2,ensure_ascii=False)+'\n')
    (folder/'BEATS.md').write_text('# Timed script and story\n\nAuthor from the brief before rendering.\n\n## Opening candidates\n\n## Beats and reading windows\n\n| Time | Visible copy / read window | Subject action and consequence | Internal event times | Camera | Handoff |\n| --- | --- | --- | --- | --- | --- |\n\n## Handoffs\n\n## Sound contacts\n\n## Polish findings\n')
    (folder/'CREDITS.md').write_text('# Credits\n\nCinetic motion library: Leonxlnx, MIT.\nReel Kit adapters: repository license.\nReel Kit signals (ShaderOrb, SankeyFlow): adapted from OrbUI and beUI, MIT; notices in src/reel-kit/signals/LICENSES.txt.\nInter and Vazirmatn: SIL Open Font License; licenses in public/reel-kit/fonts.\nRecord any supplied footage, brands and soundtrack terms here before delivery.\n')
    # A truthful, neutral starter rather than a fixed final-film template.
    (folder/'src/films/main/Film.tsx').write_text('''import React from 'react';
import {AbsoluteFill} from 'remotion';
import {ReelText} from '../../reel-kit/ReelText';
// Author original scenes from BRIEF.md. Search Reel Kit's catalog by the job.
// Use ReelText for joined scripts; many upstream character effects require adaptation.
export const Film: React.FC = () => <AbsoluteFill style={{background:'#faf9f6',justifyContent:'center',padding:100}}>
  <ReelText text="Your film starts with an idea" motion="focus" />
</AbsoluteFill>;
export const JOINS: {at:number;len:number}[]=[];
export const duration=180;
''')
    (folder/'reel-kit-project.json').write_text(json.dumps({
        'version':1,'engine':'remotion','width':width,'height':height,'fps':60,
        'language':packet['language'],
        'starter_sha256':hashlib.sha256((folder/'src/films/main/Film.tsx').read_bytes()).hexdigest(),
    },indent=2)+'\n')
    (folder/'DIRECTOR.md').write_text('# Reel Kit director\n\nRead '+str(ROOT/'skill/motion.md')+' and '+str(HERE/'CAPABILITIES.md')+'.\n\nAll 192 library entries are in src/kit/library. Search via motion_library or the Reel Kit CLI.\nUse src/reel-kit/ReelText for Kurdish/Arabic and mixed lines. Never split joined-script characters into HTML spans.\n\nInstall once with npm install, then npm run check. Use scripts/frames.mjs for previews, joins, sound and final renders, started as python '+str(HERE/'production.py')+' frames PROJECT COMMAND so it uses the GPU settings and waits for other renders. Read the bundled rendering guide before final delivery.\n')
    from compatibility import apply
    from demo_assets import install
    apply(folder)
    install(folder)
    # The scope loads fonts before legacy layout/raster hooks and preserves RTL.
    registry.write_text(registry.read_text().replace('import type React', 'import React')
        .replace("import { Film, duration } from './films/main/Film';", "import { Film, duration } from './films/main/Film';\nimport {ScriptScope} from './reel-kit/compat/ScriptScope';\nconst DirectedFilm:React.FC=()=>React.createElement(ScriptScope,{language:"+json.dumps(packet['language'])+",children:React.createElement(Film)});")
        .replace('component: Film, duration','component: DirectedFilm, duration'))
    with (folder/'DIRECTOR.md').open('a') as director:
        director.write('\nFor cinematic work read BRAND-DIRECTION.md, CINEMATIC.md and LIVING-CINEMA.md. Fill brand-plan.json from the actual brief. Choose subject-specific art and transformations; the coffee film is a construction reference, not a template. MorphSurface builds changing 3D geometry with fresh visibility bounds. CinematicSequence provides stable local clocks through real transitions. CinematicWorld is optional original scenery; choose subject-specific imagery instead when appropriate. Keep headlines above DepthField layers with an explicit foreground z-index.\n\nUse Reel Kit production.py setup/render for the matched headless browser, serial rendering, type-checking and decoded QA. Do not substitute system Chrome. Inspect actual frames; format checks cannot detect every GPU artifact. Do not deliver a silent picture as a scored film. The simple-prompt job instructions are in reel-kit-job.json when present.\n')
        director.write('\nMake the subject act and change inside the scene. A moving box/camera is not a substitute. ActiveScene provides original evolving artwork; SceneFrame gives embedded scenes their own live dimensions and time. Never Freeze a scene to fit it into a frame. Write internal event times in BEATS.md and review a locked-camera proof that isolates content motion. Honor a detailed brief just as carefully as a short prompt. Joined-script compatibility overlays are recorded in reel-kit-compatibility.json; upstream remains untouched. Demo images are original offline test illustrations, not supplied stock photos.\n')
    return {'project':str(folder),'engine':'remotion','language':packet['language'],'status':'needs_original_direction',
            'entry':str(folder/'src/films/main/Film.tsx'),'next':'Install dependencies with npm install. Author BEATS.md and Film.tsx using the catalog; preview and type-check before the full render.'}
