"""Joined-script and bilingual regression coverage for the real outline renderer."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'workflows/motion'))
import studio
import motion_text


class KurdishMotionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):studio.load_engine()

    def shape(self,text):return motion_text.shape(studio.KURDISH_FONT,text,axes={'wght':450},direction='rtl',language='ckb')

    def test_sorani_letters_join_and_read_right_to_left(self):
        line=self.shape('سڵاو کوردستان').place(90,540,600,align=.5,center_ink=True)
        self.assertGreater(line.select('سڵاو').anchor()[0],line.select('کوردستان').anchor()[0])
        joined=self.shape('بب');separate=self.shape('ب\u200cب')
        self.assertLess(joined.width(100),separate.width(100))
        self.shape('ئێ ڕ ڵ ۆ ێ ڤ ژ گ پ چ') # no missing glyphs

    def test_english_and_numbers_keep_their_order_inside_rtl(self):
        line=self.shape('ئەمە Reel Kit 2026 ـە').place(70,540,600,align=.5,center_ink=True)
        self.assertGreater(line.select('ئەمە').anchor()[0],line.select('Reel Kit').anchor()[0])
        self.assertLess(line.select('Reel').anchor()[0],line.select('Kit').anchor()[0])
        self.assertLess(line.select('2',0).anchor()[0],line.select('6').anchor()[0])
        mixed=self.shape('Reel Kit بۆ کوردی و English').place(70,540,600,align=.5,center_ink=True)
        self.assertGreater(mixed.select('Reel Kit').anchor()[0],mixed.select('English').anchor()[0])

    def test_auto_font_and_rtl_reveal_are_deterministic(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as temp:
            plan={'version':1,'width':480,'height':480,'fps':60,'language':'ckb','direction':'rtl','scenes':[
                {'duration':1,'elements':[{'type':'text','text':'سڵاو کوردستان','x':240,'y':240,'size':52,
                  'keyframes':[{'t':0,'reveal':0},{'t':1,'reveal':1,'ease':'linear'}]}]}]}
            frame,_=studio.build(plan,Path(temp));first=frame(.35,21);frame(.8,48)
            np.testing.assert_array_equal(first,frame(.35,21))
            mask=np.max(np.abs(first.astype(float)-[250,249,246]),axis=2)>32
            self.assertGreater(np.where(mask)[1].mean(),240)

    def test_explicit_bidi_isolates_have_an_actionable_fallback(self):
        with self.assertRaisesRegex(ValueError,'browser ReelText'):
            self.shape('کوردی \u2066Reel Kit\u2069')

    def test_studio_word_motion_and_shared_text_preserve_shaped_kurdish(self):
        import kinetic
        old=self.shape('سڵاو کوردستان').place(80,540,600,align=.5,center_ink=True)
        new=self.shape('سڵاو جیهان').place(80,540,600,align=.5,center_ink=True)
        phrase=kinetic.Phrase(old)
        self.assertEqual([part.text for part in phrase.parts],['سڵاو','کوردستان'])
        self.assertGreater(phrase.parts[0].anchor()[0],phrase.parts[1].anchor()[0])
        shared=kinetic.SharedText(old,new,'سڵاو')
        self.assertGreater(shared.path(.5).countPoints(),0)


if __name__=='__main__':unittest.main()
