"""Shared headless-Chrome setup for render.py and shot.py."""
import os,sys
from playwright.sync_api import sync_playwright
_MAC='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
def chrome_kwargs():
    kw=dict(args=['--no-sandbox','--allow-file-access-from-files'])
    if os.environ.get('CHROME'): kw['executable_path']=os.environ['CHROME']
    elif os.path.exists('/usr/bin/google-chrome'): kw['executable_path']='/usr/bin/google-chrome'
    elif os.path.exists(_MAC): kw['executable_path']=_MAC
    return kw
def open_scene(p,W=1080,H=1920):
    """Launch Chrome, open scene.html and wait until every script (and three.js, if installed) has loaded."""
    b=p.chromium.launch(**chrome_kwargs())
    pg=b.new_page(viewport={'width':W,'height':H}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file://'+os.path.join(os.path.dirname(os.path.abspath(__file__)),'scene.html'))
    try: pg.wait_for_function('window.READY===true',timeout=20000)
    except Exception: sys.exit('scene page did not finish loading: '+repr(errs))
    pg.wait_for_timeout(1500)
    if errs: sys.exit('page errors: '+repr(errs))
    return b,pg
