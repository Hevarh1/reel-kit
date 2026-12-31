"""Shared headless-Chrome setup for render.py and shot.py."""
import base64,os,sys
from playwright.sync_api import sync_playwright
_MAC='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
def chrome_kwargs():
    kw=dict(args=['--no-sandbox','--allow-file-access-from-files'])
    if os.environ.get('CHROME'): kw['executable_path']=os.environ['CHROME']
    elif os.path.exists('/usr/bin/google-chrome'): kw['executable_path']='/usr/bin/google-chrome'
    elif os.path.exists(_MAC): kw['executable_path']=_MAC
    return kw
def open_scene(p,W=1080,H=1920,free_running=False):
    """Launch Chrome, open scene.html and wait until every script (and three.js, if installed) has loaded.
    free_running: draw as soon as asked instead of waiting for the next 60 Hz screen refresh."""
    kw=chrome_kwargs()
    if free_running: kw['args']+=['--disable-frame-rate-limit','--disable-gpu-vsync']
    b=p.chromium.launch(**kw)
    pg=b.new_page(viewport={'width':W,'height':H}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+os.path.join(os.path.dirname(os.path.abspath(__file__)),'scene.html'))
    try: pg.wait_for_function('window.READY===true',timeout=20000)
    except Exception: sys.exit('scene page did not finish loading: '+repr(errs))
    pg.wait_for_timeout(1500)
    if errs: sys.exit('page errors: '+repr(errs))
    return b,pg
def quick_shots(pg,W=1080,H=1920):
    """Return shoot(t) -> PNG bytes of the scene at t seconds, or None when nothing is visible: the same pixels as
    renderAt(t) and pg.screenshot(type='png',omit_background=True), but quicker.
    It uses Chrome's quick lossless PNG setting, which Playwright has no option for. Two steps keep the pixels the same,
    because how Chrome draws a scaled layer depends on the frames before it: the background is switched around every shot,
    as Playwright does, and renderAt waits for an animation frame, so the previous shot has always been finished first."""
    cdp=pg.context.new_cdp_session(pg); bg='Emulation.setDefaultBackgroundColorOverride'
    def shoot(t):
        if not pg.evaluate(f"new Promise((ok,bad)=>requestAnimationFrame(()=>{{try{{ok(renderAt({t}))}}catch(e){{bad(e)}}}}))"): return None
        cdp.send(bg,{'color':{'r':0,'g':0,'b':0,'a':0}})
        r=cdp.send('Page.captureScreenshot',{'format':'png','optimizeForSpeed':True,'captureBeyondViewport':False,'clip':{'x':0,'y':0,'width':W,'height':H,'scale':1}})
        cdp.send(bg,{})
        return base64.b64decode(r['data'])
    return shoot
