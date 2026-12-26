"""Coverage for catalog access, project scaffolding and all Studio handoffs."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'workflows/motion'))
import studio
import library


class MotionLibraryTest(unittest.TestCase):
    def test_complete_catalog_points_to_real_sources_and_flags_character_effects(self):
        entries=library.entries()
        self.assertEqual(sum(e['engine']=='remotion' and not e.get('collection') for e in entries),192)
        recipes=[e for e in entries if e.get('collection')]
        self.assertEqual({e['collection'] for e in recipes},{'atlas','signals'})
        for entry in recipes:
            self.assertIn(f"export const {entry['name']}",(ROOT/entry['source']).read_text(),entry['name'])
        self.assertTrue(any(e['name']=='SeatSweep' for e in library.search('seat counter')['matches']))
        for query,name in [('sankey data chart','SankeyFlow'),('ai voice orb','ShaderOrb')]:
            self.assertEqual(library.search(query)['matches'][0]['name'],name)
        for entry in entries:self.assertTrue((ROOT/entry['source']).exists(),entry['source'])
        tracked=next(e for e in entries if e['name']=='TrackedType')
        self.assertEqual(tracked['joined_script'],'adapt_required')
        self.assertEqual(tracked['reel_kit_verification']['status'],'sampled_fixture_passed')
        for name in ['ActiveScene','SceneFrame','ContentMotionReview']:
            self.assertTrue(any(e['name']==name for e in library.search(name)['matches']))
        result=library.search('lens transition','turn','ckb')
        self.assertTrue(any(e['name']=='LensIris' for e in result['matches']))

    def test_brief_supplies_defaults_without_replacing_the_actual_idea(self):
        packet=library.brief_packet('بیرۆکەکانم بکە بە ڤیدیۆیەکی جوان')
        self.assertEqual(packet['font'],'Vazirmatn');self.assertEqual(packet['direction'],'rtl')
        self.assertEqual(len(packet['treatments']),7)
        self.assertIn('internal_timeline',packet['motion_layers'])
        self.assertTrue(any(e['name']=='ActiveScene' for e in packet['subject_tools']['matches']))
        self.assertEqual(library.brief_packet('An elegant product film')['font'],'Inter')

    def test_every_studio_transition_preserves_deterministic_rgb_frames(self):
        import numpy as np
        with tempfile.TemporaryDirectory() as temp:
            for transition in studio.TRANSITIONS:
                with self.subTest(transition=transition):
                    plan={'version':1,'width':240,'height':240,'fps':60,'language':'ckb','direction':'rtl','scenes':[
                        {'duration':1,'elements':[{'type':'text','text':'بیرۆکە','x':120,'y':120,'size':42}]},
                        {'duration':1,'transition':transition,'elements':[{'type':'text','text':'ڤیدیۆ','x':120,'y':120,'size':42,'fill':'#315cce'}]}]}
                    frame,_=studio.build(plan,Path(temp));before=frame(1.15,69)
                    self.assertEqual(before.shape,(240,240,3));self.assertEqual(before.dtype,np.uint8)
                    frame(1.9,114);np.testing.assert_array_equal(before,frame(1.15,69))

    def test_remotion_scaffold_includes_full_library_and_local_bilingual_fonts(self):
        import json
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)/'film'
            result=studio.create_project(folder,'An original Kurdish explainer',language='ckb',engine='remotion')
            self.assertEqual(result['engine'],'remotion')
            self.assertTrue((folder/'src/kit/library/type/TrackedType.tsx').exists())
            self.assertTrue((folder/'src/reel-kit/ReelText.tsx').exists())
            for name in ('index.ts','ShaderOrb.tsx','SankeyFlow.tsx','LICENSES.txt'):
                self.assertTrue((folder/'src/reel-kit/signals'/name).is_file(),name)
            self.assertTrue((folder/'public/reel-kit/fonts/Vazirmatn.ttf').exists())
            self.assertIn('DOM.Iterable',json.loads((folder/'tsconfig.json').read_text())['compilerOptions']['lib'])
            self.assertEqual(json.loads((folder/'direction.json').read_text())['direction'],'rtl')
            self.assertFalse((folder/'node_modules').exists())


if __name__=='__main__':unittest.main()
