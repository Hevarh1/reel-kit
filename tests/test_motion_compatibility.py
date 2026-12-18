"""Regression tests for the defects exposed by the full bilingual render audit."""
import hashlib,json,subprocess,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'workflows/motion'))
import studio,compatibility,content_motion

def hashes(folder):return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in folder.rglob('*') if p.is_file()}
class CompatibilityTest(unittest.TestCase):
 def test_joined_units_preserve_mixed_words_marks_and_whitespace(self):
  uri=(ROOT/'workflows/motion/compat/units.ts').as_uri()
  code="import {joined,motionUnits} from "+json.dumps(uri)+";const strings=['سڵاو کوردستان','ئەمە Reel Kit 2026 ـە','بە\u200cکوردی','کُردی  نوێ','English 2030'];console.log(JSON.stringify(strings.map(text=>({text,joined:joined(text),units:motionUnits(text)}))));"
  result=json.loads(subprocess.check_output(['node','--input-type=module','-e',code],text=True))
  for row in result:self.assertEqual(''.join(row['units']),row['text'])
  self.assertEqual(result[0]['units'],['سڵاو',' ','کوردستان'])
  self.assertIn('2026',result[1]['units']);self.assertIn('Reel',result[1]['units'])
  self.assertEqual(result[4]['units'],list('English 2030'))
  self.assertFalse(result[4]['joined'])
 def test_generated_overlays_are_idempotent_and_vendor_is_unchanged(self):
  vendor=ROOT/'vendor/cinetic/skills/cinetic/kit/src/kit';before=hashes(vendor)
  with tempfile.TemporaryDirectory() as temp:
   project=Path(temp)/'film';studio.create_project(project,'پرۆمۆیەکی سینەمایی',engine='remotion',language='ckb')
   initial=hashes(project/'src');compatibility.apply(project);self.assertEqual(initial,hashes(project/'src'))
   registry=(project/'src/films.ts').read_text();self.assertIn('ScriptScope',registry);self.assertIn('"ckb"',registry)
   self.assertTrue((project/'src/reel-kit/SceneFrame.tsx').is_file());self.assertTrue((project/'src/reel-kit/ActiveScene.tsx').is_file())
   self.assertIn('NativeTrackedType',(project/'src/kit/library/type/TrackedType.tsx').read_text())
   self.assertIn('JoinedCaret',(project/'src/kit/library/camera/CaretCam.tsx').read_text())
   self.assertIn('dir="ltr"',(project/'src/kit/type.tsx').read_text())
   self.assertTrue((project/'public/img/reel-art-0.svg').is_file())
  self.assertEqual(before,hashes(vendor))
 def test_content_probe_ignores_motion_outside_the_selected_interior(self):
  import cv2,numpy as np
  with tempfile.TemporaryDirectory() as temp:
   movie=Path(temp)/'proof.mp4';writer=cv2.VideoWriter(str(movie),cv2.VideoWriter_fourcc(*'mp4v'),12,(160,100))
   self.assertTrue(writer.isOpened())
   for i in range(24):
    frame=np.full((100,160,3),24,'uint8');cv2.rectangle(frame,(100+i%16,20),(116+i%16,80),(220,150,90),-1);writer.write(frame)
   writer.release()
   r=content_motion.inspect(movie,[{'name':'static interior','x':.05,'y':.2,'width':.35,'height':.6},{'name':'moving subject','x':.6,'y':.15,'width':.35,'height':.7}])
   self.assertFalse(r['regions'][0]['motion_observed']);self.assertTrue(r['regions'][1]['motion_observed'])
 def test_content_regions_must_be_finite_and_inside_the_picture(self):
  for region in [{'x':0,'y':0,'width':2,'height':1},{'x':float('nan'),'y':0,'width':1,'height':1}]:
   with self.assertRaises(ValueError):content_motion.inspect('/not/read',[region])
if __name__=='__main__':unittest.main()
