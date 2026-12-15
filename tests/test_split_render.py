"""Regression check: a split-panel frame must not depend on render order."""
import sys
import tempfile
import unittest
from pathlib import Path
from shutil import copy2

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'graphics'))
from _browser import chrome_kwargs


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
                finally:
                    browser.close()

if __name__ == '__main__': unittest.main()
