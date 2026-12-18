"""Capture real Reel Kit visual-beat output in an isolated scene."""
import json, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
scene=HERE/'scene'; scene.mkdir(exist_ok=True)
(scene/'work').mkdir(exist_ok=True)
for name in ('scene.html','themes.js','lib.js','overlays.js','visual-beats.js','finish.js'):
    shutil.copy2(ROOT/'graphics'/name,scene/name)
if not (scene/'node_modules').exists():
    (scene/'node_modules').symlink_to(ROOT/'graphics/node_modules',target_is_directory=True)
(scene/'config.js').write_text("const TEXT={dir:'ltr',font:\"'Inter',sans-serif\"};const THEME='night';const PALETTE=null;const HALF=[];const TK=[];const ZOOMS=[];const CUTS=[];const CAP_Y={normal:1400,split:800,low:1450,takeover:1400};")
(scene/'work/words.js').write_text('const CHUNKS='+json.dumps([{'t0':0,'end':10,'words':[{'w':'Make','t0':0},{'w':'ideas','t0':.22,'hl':True},{'w':'visible','t0':.42}]}])+';')
svg='''<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute"><defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#203d61"/><stop offset="1" stop-color="#7ba5ab"/></linearGradient></defs><rect width="1080" height="1920" fill="url(#sky)"/><circle cx="800" cy="380" r="190" fill="#f6df9f"/><path d="M0 1060L190 670 400 1000 670 630 1080 1100V1920H0Z" fill="#687e79"/><path d="M0 1220L220 900 470 1140 810 780 1080 1120V1920H0Z" fill="#3c6059"/><path d="M0 1420L300 1100 620 1430 890 1040 1080 1220V1920H0Z" fill="#24483d"/></svg>'''
html=(scene/'scene.html').read_text().replace('<body>','<body>'+svg).replace('</style>','body{transform:scale(.6666666667);transform-origin:0 0}</style>')
(scene/'scene.html').write_text(html)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args=['--no-sandbox','--allow-file-access-from-files'])
    page=browser.new_page(viewport={'width':720,'height':1280},device_scale_factor=1)
    for kind in ('kinetic','orbit','diagram'):
        folder=HERE/'assets'/kind;folder.mkdir(parents=True,exist_ok=True)
        (scene/'timeline.js').write_text('visualBeat('+json.dumps({'kind':kind,'a':0,'b':10,'title':'MAKE IT<br>VISIBLE','subtitle':'A story worth sharing','accent':'#cbfa52','accent2':'#52d4df'})+');')
        page.goto((scene/'scene.html').as_uri());page.wait_for_function('window.READY===true')
        page.evaluate('document.fonts.ready')
        for n in range(90):
            page.evaluate('t=>renderAt(t)',n/60+.06)
            page.screenshot(path=str(folder/f'{n:03}.png'))
        print('Captured',kind,flush=True)
    browser.close()
