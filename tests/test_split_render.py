"""Regression check: a split-panel frame must not depend on render order."""
import sys
import tempfile
import unittest
from pathlib import Path
from shutil import copy2

import cv2
import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'graphics'))
from _browser import chrome_kwargs, quick_shots


class SplitRenderTest(unittest.TestCase):
    def test_seek_then_return_to_same_frame(self):
        with tempfile.TemporaryDirectory() as directory:
            scene = Path(directory)
            for name in ('scene.html','themes.js','lib.js','overlays.js','visual-beats.js','finish.js'):
                copy2(ROOT / 'graphics' / name, scene / name)
            if (ROOT / 'graphics/node_modules').exists():
                (scene / 'node_modules').symlink_to(ROOT / 'graphics/node_modules', target_is_directory=True)
            (scene / 'work').mkdir()
            (scene / 'work/words.js').write_text("const CHUNKS=[{t0:0,end:5,words:[{w:'Test',t0:0,hl:true}]}];")
            (scene / 'config.js').write_text("const TEXT={dir:'rtl',font:\"'Vazirmatn'\"};const THEME='cyber';const PALETTE=null;const HALF=[{a:1,b:4}];const TK=[];const ZOOMS=[];const CUTS=[];const CAP_Y={normal:1330,split:800,low:1450,takeover:1400};")
            (scene / 'timeline.js').write_text("quoteCard({a:0,b:5,title:'Test'});statCard({a:0,b:5,x:30,y:600,value:'72%',label:'Test'});chatCard({a:0,b:5,x:450,y:950,message:'Hello'});progressBar({a:0,b:5,label:'Test'});visualBeat({kind:'orbit',a:0,b:5,title:'Test'});")
            with sync_playwright() as pw:
                browser = pw.chromium.launch(**chrome_kwargs())
                try:
                    page = browser.new_page(viewport={'width':1080,'height':1920})
                    errors=[]
                    page.on('pageerror',lambda error:errors.append(str(error)))
                    page.goto((scene / 'scene.html').as_uri())
                    page.wait_for_function('window.READY===true')
                    page.evaluate('renderAt(2)')
                    page.evaluate('document.fonts.ready')
                    page.wait_for_timeout(800)
                    first=page.screenshot()
                    page.evaluate('renderAt(4.9)')
                    page.evaluate('renderAt(2)')
                    page.wait_for_timeout(300)
                    self.assertFalse(errors, errors)
                    self.assertEqual(first,page.screenshot())
                    # render.py's quicker capture must give the same transparent picture as Playwright's own. Drawing the same
                    # moment twice can itself move a few edge pixels in Chrome (7 of 2 million here), so allow a handful
                    pixels=lambda png: cv2.imdecode(np.frombuffer(png,np.uint8),cv2.IMREAD_UNCHANGED)
                    shoot=quick_shots(page)
                    for t in (.5,2,4.5):
                        page.evaluate(f'renderAt({t})')
                        page.wait_for_timeout(300)
                        expected=pixels(page.screenshot(type='png',omit_background=True))
                        self.assertEqual(expected.shape,(1920,1080,4))
                        actual=pixels(shoot(t))
                        self.assertEqual(expected.shape,actual.shape)
                        self.assertLess(int((expected!=actual).any(axis=2).sum()),50,f'capture differs at {t} s')
                finally:
                    browser.close()

if __name__ == '__main__': unittest.main()
