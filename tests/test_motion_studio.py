"""Production regressions: workspace boundaries, deterministic motion and encoding."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'workflows/motion'))
import studio


def plan():
    return {'version':1,'width':240,'height':240,'fps':12,'scenes':[
        {'duration':.5,'background':'#faf9f6','elements':[
            {'type':'rect','x':120,'y':120,'width':80,'height':80,'fill':'#154cf7',
             'keyframes':[{'t':0,'x':50},{'t':.5,'x':190,'ease':'linear'}]},
            {'type':'text','text':'Go','x':120,'y':70,'size':38}]},
        {'duration':.5,'background':'#101416','transition':'bands','elements':[
            {'type':'ellipse','x':120,'y':120,'width':100,'height':60,'fill':'#d0fb55'}]}],
        'audio':{'effects':[{'time':.2,'kind':'tick','volume':.15}]}}


class MotionStudioTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.workspace=Path(self.temp.name)
    def tearDown(self):self.temp.cleanup()

    def test_original_project_preserves_brief_and_requires_authored_scenes(self):
        folder=self.workspace/'film';studio.create_project(folder,'A word becomes a wave')
        self.assertIn('A word becomes a wave',(folder/'brief.md').read_text())
        with self.assertRaises(ValueError):studio.validate(json.loads((folder/'plan.json').read_text()),folder)
        with self.assertRaises(FileExistsError):studio.create_project(folder,'Another idea')

    def test_rejects_nonfinite_and_executable_fields_before_render(self):
        for mutate in (
            lambda p:p.update(fps=float('nan')),
            lambda p:p['scenes'][0].update(duration=.51),
            lambda p:p['scenes'][0]['elements'][0].update(x=float('inf')),
            lambda p:p['scenes'][0]['elements'][0].update(script='fetch("https://example.com")'),
            lambda p:p['scenes'][0]['elements'][0].update(keyframes=[{'t':.3,'x':1},{'t':.1,'x':2}]),
            lambda p:p['scenes'][0]['elements'][0].update(keyframes=[{'t':0,'scale':0}]),
        ):
            p=plan();mutate(p)
            with self.assertRaises(ValueError):studio.validate(p,self.workspace)

    def test_asset_and_output_symlink_escape(self):
        with tempfile.TemporaryDirectory() as outside:
            foreign=Path(outside);(foreign/'image.png').write_bytes(b'not loaded during validation')
            (self.workspace/'escape').symlink_to(foreign,target_is_directory=True)
            p=plan();p['scenes'][0]['elements']=[{'type':'image','src':'escape/image.png'}]
            with self.assertRaises(ValueError):studio.validate(p,self.workspace)
            with self.assertRaises(ValueError):studio.check_output(self.workspace/'escape/movie.mp4',self.workspace,'.mp4')

    def test_frame_is_independent_of_seek_order(self):
        import numpy as np
        frame,_=studio.build(plan(),self.workspace)
        before=frame(.65,8);frame(.9,11);frame(.05,0)
        np.testing.assert_array_equal(before,frame(.65,8))
        self.assertFalse(np.array_equal(frame(.05,0),frame(.4,5)))

    def test_spaces_preserve_glyph_association_and_advance(self):
        studio.load_engine()
        from motion_text import shape
        single=shape(studio.FONT,'A',axes={'wght':450})
        spaced=shape(studio.FONT,'A A',axes={'wght':450})
        self.assertEqual(spaced._path.countVerbs(),2*single._path.countVerbs())
        self.assertGreater(spaced.width(100),2*single.width(100))
        clusters=spaced.place(100,0,0).clusters
        self.assertEqual([c.text for c in clusters],['A','A'])
        self.assertGreater(clusters[1].ink[0]-clusters[0].ink[2],10)

    def test_local_image_and_stroke_only_path_layers(self):
        import cv2
        import numpy as np
        picture=np.zeros((10,10,3),np.uint8);picture[:,:,2]=255
        cv2.imwrite(str(self.workspace/'red.png'),picture)
        p=plan();p['scenes']= [{'duration':.5,'elements':[
            {'type':'image','src':'red.png','x':120,'y':120,'width':40,'height':40},
            {'type':'path','x':20,'y':20,'fill':'none','stroke':'#154cf7','stroke_width':4,
             'commands':[['M',0,0],['L',60,0],['L',60,60],['Z']]}]}]
        frame,_=studio.build(p,self.workspace);im=frame(.2,2)
        np.testing.assert_array_equal(im[120,120],[255,0,0])
        np.testing.assert_array_equal(im[30,50],[250,249,246])

    def test_real_jump_palette_and_determinism(self):
        import numpy as np
        p={'version':1,'width':480,'height':270,'fps':60,'scenes':[{'kind':'jump','duration':5,'ink':'Cobalt'}]}
        frame,_=studio.build(p,self.workspace);before=frame(4.5,270)
        frame(1,60);np.testing.assert_array_equal(before,frame(4.5,270))
        p['scenes'][0]['ink']='Coral';coral,_=studio.build(p,self.workspace)
        self.assertFalse(np.array_equal(before,coral(4.5,270)))

    def test_png_preview_and_encoded_movie(self):
        png=self.workspace/'proof.png';studio.preview(plan(),png,self.workspace,[.2,.7])
        self.assertEqual(png.read_bytes()[:8],b'\x89PNG\r\n\x1a\n')
        with self.assertRaises(FileExistsError):studio.preview(plan(),png,self.workspace,[.2])
        target=self.workspace/'film.mp4';studio.render(plan(),target,self.workspace)
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(target)]))
        video=next(s for s in probe['streams'] if s['codec_type']=='video')
        audio=next(s for s in probe['streams'] if s['codec_type']=='audio')
        self.assertEqual(video['nb_read_frames'],'12');self.assertEqual(video['width'],240)
        self.assertEqual(video['color_primaries'],'bt709');self.assertEqual(video['color_transfer'],'bt709')
        self.assertEqual(audio['sample_rate'],'48000');self.assertEqual(audio['channels'],2)
        data=target.read_bytes()
        with self.assertRaises(FileExistsError):studio.render(plan(),target,self.workspace)
        self.assertEqual(data,target.read_bytes())


if __name__=='__main__':unittest.main()
