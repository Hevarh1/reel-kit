"""User-facing simple-prompt routing and the original-source production boundary."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'workflows/motion'))
import library
import prompt_film
import production


class PromptFilmTest(unittest.TestCase):
    def test_requested_output_language_overrides_prompt_script(self):
        cases=[('Make a cinematic promo in Kurdish','ckb'),
               ('A Kurdish promo for my app','ckb'),
               ('An English promo about Kurdish fonts','en'),
               ('پرۆمۆیەکی سینەمایی بە ئینگلیزی دروست بکە','en'),
               ('پرۆمۆیەکی سینەمایی بە زمانی ئینگلیزی دروست بکە','en'),
               ('پرۆمۆیەکی سینەمایی دروست بکە','ckb'),
               ('A cinematic promo in English','en')]
        for text,expected in cases:
            with self.subTest(text=text):
                packet=library.brief_packet(text)
                self.assertEqual(packet['language'],expected)
                self.assertEqual(packet['direction'],'rtl' if expected=='ckb' else 'ltr')
        self.assertEqual(library.brief_packet('A promo in Kurdish','en')['language'],'en')

    def test_cinematic_prompts_reach_camera_and_transition_tools_in_both_languages(self):
        for text in ['Make a cinematic promo','پرۆمۆیەکی سینەمایی دروست بکە']:
            packet=library.brief_packet(text)
            self.assertEqual(packet['recommended_treatment'],'cinematic')
            names={entry['name'] for entry in packet['tools']['matches']}
            self.assertTrue({'FaceDive','WhipGate','DepthField','LightSweep'} <= names)

    def test_one_prompt_creates_original_job_with_local_fonts_and_complete_handoff(self):
        with tempfile.TemporaryDirectory(prefix='reel kit ') as temp:
            result=prompt_film.start('Make a cinematic video in Kurdish',temp)
            folder=Path(result['project'])
            self.assertEqual(result['language'],'ckb')
            self.assertEqual(result['engine'],'remotion')
            self.assertEqual(result['status'],'needs_authored_film')
            self.assertTrue((folder/'src/reel-kit/CinematicWorld.tsx').is_file())
            self.assertTrue((folder/'public/reel-kit/fonts/Vazirmatn.ttf').is_file())
            self.assertTrue((folder/'CINEMATIC.md').is_file())
            job=json.loads((folder/'reel-kit-job.json').read_text())
            self.assertEqual(set(job['commands']),{'setup','proof','final'})
            self.assertIn(str(folder),job['commands']['final'])
            # Scaffolding must never be mistaken for a completed, authored film.
            with self.assertRaisesRegex(ValueError,'not been authored'):
                production.render(folder)
            with self.assertRaises(FileExistsError):
                prompt_film.start('A different video',temp,project=folder.name)

    def test_plain_bilingual_descriptions_receive_live_cinema_handoff(self):
        for prompt,language in [('Show how my coffee brand comes to life','en'),
                                ('بیرۆکەی قاوەخانەکەم بکە بە ڤیدیۆ','ckb')]:
            with self.subTest(language=language),tempfile.TemporaryDirectory() as temp:
                job=prompt_film.start(prompt,temp)
                folder=Path(job['project'])
                self.assertEqual(job['language'],language)
                self.assertEqual(job['recommended_treatment'],'cinematic')
                self.assertEqual(job['motion_standard']['guide'],'LIVING-CINEMA.md')
                for name in ['CinematicSequence','SceneFrame','ActiveScene','ReelText']:
                    self.assertTrue((folder/f'src/reel-kit/{name}.tsx').is_file())
                self.assertIn('Internal event times',(folder/'BEATS.md').read_text())
                self.assertTrue((folder/'LIVING-CINEMA.md').is_file())
                self.assertIn('same local clock',job['instructions'])
                self.assertEqual(job['motion_standard'],json.loads((folder/'direction.json').read_text())['motion_standard'])
        self.assertEqual(library.brief_packet('A minimal editorial coffee film')['recommended_treatment'],'editorial')
        self.assertEqual(library.brief_packet('A playful coffee film')['recommended_treatment'],'playful')

    def test_brand_handoff_has_no_coffee_profile_or_supported_brand_allowlist(self):
        cases=[('A Luma skincare promo: liquid ribbons become a serum bottle','en'),
               ('A Pulse headphones promo: sound waves become headphones','en'),
               ('A functional drink brand film','en'),
               ('Show a software brand turning scattered tasks into a completed project','en'),
               ('پرۆمۆیەک بۆ براندی پۆشاک؛ قوماش ببێتە جل','ckb'),
               ('پرۆمۆیەک بۆ نانەواخانە؛ هەویر ببێتە نان','ckb')]
        for brief,language in cases:
            with self.subTest(brief=brief):
                packet=library.brief_packet(brief)
                self.assertEqual(packet['language'],language)
                self.assertEqual(packet['recommended_treatment'],'cinematic')
                direction=packet['brand_direction']
                self.assertEqual(direction['brief'],brief)
                self.assertEqual(set(direction['render_paths']),{'physical','digital','graphic','footage'})
                self.assertNotIn('coffee',direction['render_paths']['physical'].lower())
        for brief,language in [cases[0],cases[-2]]:
            with tempfile.TemporaryDirectory() as temp:
                job=prompt_film.start(brief,temp)
                folder=Path(job['project']);plan=json.loads((folder/'brand-plan.json').read_text())
                self.assertEqual(plan['brief'],brief);self.assertEqual(plan['language'],language)
                self.assertIsNone(plan['brand']['name'])
                self.assertEqual(plan['shots'],[])
                self.assertTrue((folder/'BRAND-DIRECTION.md').is_file())
                self.assertTrue((folder/'src/reel-kit/MorphSurface.ts').is_file())
                self.assertEqual(job['brand_direction']['plan_file'],'brand-plan.json')
                self.assertIn('subject-specific',job['instructions'])

    def test_gallery_picks_are_real_items_carried_into_the_job(self):
        sys.path.append(str(ROOT/'workflows/motion/gallery'))
        import items
        known=items.items()
        self.assertEqual(len(known),len({i['id'] for i in known}))
        for entry in known:
            if entry['preview']:
                self.assertTrue((ROOT/'docs/gallery/clips'/(entry['preview']+'.mp4')).is_file(),entry['id'])
        with tempfile.TemporaryDirectory() as temp:
            job=prompt_film.start('A ticket drop',temp,picks=['SeatSweep','style-editorial','SeatSweep','SankeyFlow'])
            saved=json.loads((Path(job['project'])/'reel-kit-job.json').read_text())
            self.assertEqual([p['id'] for p in saved['picks']],['SeatSweep','style-editorial','SankeyFlow'])
            self.assertIn('use every one',saved['instructions'])
            self.assertTrue((Path(job['project'])/'src/reel-kit/atlas/Scenes.tsx').is_file())
            with self.assertRaisesRegex(ValueError,'Unknown pick'):
                prompt_film.start('A ticket drop',temp,project='bad',picks=['nope'])
            self.assertFalse((Path(temp)/'bad').exists())

    def test_project_cannot_escape_workspace_through_path_or_symlink(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            workspace=Path(temp)
            (workspace/'link').symlink_to(outside,target_is_directory=True)
            for name in ['../escape','link/escape',outside]:
                with self.subTest(name=name),self.assertRaises(ValueError):
                    prompt_film.start('A film',workspace,project=name)


if __name__=='__main__':unittest.main()
