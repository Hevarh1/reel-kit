"""Checks for the footage tools that need no browser: machine sizing, the parts plan, the one-pass delivery check
and the composite with and without zoom. The video checks need ffmpeg and ffprobe."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'graphics'))
import _machine

FFMPEG = bool(shutil.which('ffmpeg') and shutil.which('ffprobe'))
ENCODE = ['-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-video_track_timescale', '30000']


def run(*args, **kw):
    return subprocess.run([str(a) for a in args], capture_output=True, text=True, **kw)


def counted(path):
    out = run('ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', path)
    return int(out.stdout.strip())


class MachineTest(unittest.TestCase):
    def test_auto_is_at_least_one(self):
        os.environ.pop('REEL_JOBS', None)
        jobs, why = _machine.auto_jobs()
        self.assertGreaterEqual(jobs, 1)
        self.assertLessEqual(jobs, _machine.CAP)
        self.assertIn('fast cores', why)

    def test_override(self):
        os.environ['REEL_JOBS'] = '3'
        try:
            self.assertEqual(_machine.auto_jobs(), (3, 'REEL_JOBS'))
        finally:
            del os.environ['REEL_JOBS']

    def test_low_power_and_memory_hold_it_back(self):
        os.environ.pop('REEL_JOBS', None)
        saved = (_machine.fast_cores, _machine.free_gb, _machine.fanless, _machine.low_power)
        try:
            _machine.fast_cores, _machine.fanless, _machine.low_power = (lambda: 8), (lambda: False), (lambda: False)
            _machine.free_gb = lambda: 64.0
            self.assertEqual(_machine.auto_jobs()[0], _machine.CAP)
            _machine.free_gb = lambda: 5.5
            self.assertEqual(_machine.auto_jobs()[0], 2)
            _machine.free_gb = lambda: 0.5
            self.assertEqual(_machine.auto_jobs()[0], 1)
            _machine.free_gb = lambda: 64.0
            _machine.fanless = lambda: True
            self.assertEqual(_machine.auto_jobs()[0], 2)
            _machine.low_power = lambda: True
            self.assertEqual(_machine.auto_jobs()[0], 1)
        finally:
            _machine.fast_cores, _machine.free_gb, _machine.fanless, _machine.low_power = saved


class PartsPlanTest(unittest.TestCase):
    def plan(self, *args):
        return run(sys.executable, ROOT / 'graphics/parts.py', *args, '--plan', '--jobs', '2')

    def test_ranges_cover_the_request_without_gaps(self):
        out = self.plan('0', '2000').stdout.splitlines()
        self.assertEqual(out[1:], ['g0  --f0 0 --f1 900', 'g1  --f0 900 --f1 1800', 'g2  --f0 1800 --f1 2000'])
        self.assertTrue(out[0].startswith('3 parts, 2 at once'))

    def test_only_keeps_the_numbering(self):
        result = self.plan('100', '1000', '--size', '300', '--only', 'g1')
        self.assertEqual(result.stdout.splitlines()[1:], ['g0  --f0 100 --f1 400', 'g1  --f0 400 --f1 700', 'g2  --f0 700 --f1 1000'])
        self.assertTrue(result.stdout.startswith('1 part, 1 at once'))
        self.assertNotEqual(self.plan('0', '10', '--only', 'g5').returncode, 0)


@unittest.skipUnless(FFMPEG, 'needs ffmpeg and ffprobe')
class DeliveryCheckTest(unittest.TestCase):
    def test_one_pass_finds_what_separate_passes_found(self):
        with tempfile.TemporaryDirectory() as directory:
            reel = Path(directory) / 'reel.mp4'
            # 1 s picture, 1 s black, then one still frame held for 2 s; the sound stops after 1 s
            graph = ("[0:v]trim=0:1,setpts=PTS-STARTPTS[a];[1:v]trim=0:1,setpts=PTS-STARTPTS[b];"
                     "[0:v]trim=start_frame=40:end_frame=41,loop=loop=59:size=1,setpts=N/30/TB[c];[a][b][c]concat=n=3:v=1,format=yuv420p[v];"
                     "[2:a]volume=0:enable='gte(t,1)'[s]")
            made = run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc2=s=1080x1920:r=30', '-f', 'lavfi', '-i', 'color=black:s=1080x1920:r=30',
                       '-f', 'lavfi', '-i', 'sine=f=300:r=48000', '-filter_complex', graph, '-map', '[v]', '-map', '[s]', '-t', '4', *ENCODE, '-c:a', 'aac', reel)
            self.assertEqual(made.returncode, 0, made.stderr)
            frames = counted(reel)
            result = run(sys.executable, ROOT / 'qa/check.py', reel, '--fps', '30', '--frames', frames)
            rows = {line[6:].split('  ')[0].strip(): line[:4].strip() for line in result.stdout.splitlines() if line[:4].strip() in ('PASS', 'WARN', 'FAIL')}
            self.assertEqual(rows['frame count'], 'PASS', result.stdout)
            self.assertIn(f'{frames} (clean cut has {frames})', result.stdout)
            self.assertEqual(rows['black frames'], 'WARN', result.stdout)
            self.assertEqual(rows['frozen picture >1.5 s'], 'WARN', result.stdout)
            self.assertEqual(rows['silence >1 s'], 'WARN', result.stdout)
            self.assertIn('LUFS', result.stdout)
            self.assertEqual(result.returncode, 0, result.stdout)
            wrong = run(sys.executable, ROOT / 'qa/check.py', reel, '--fps', '30', '--frames', frames + 1)
            self.assertEqual(wrong.returncode, 1)


@unittest.skipUnless(FFMPEG, 'needs ffmpeg and ffprobe')
class CompositeTest(unittest.TestCase):
    def test_parts_with_and_without_zoom_keep_every_frame(self):
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            for name, source in (('clean', 'testsrc2=s=270x480:r=30'), ('rgb', 'testsrc=s=270x480:r=30'), ('alpha', 'color=gray:s=270x480:r=30')):
                made = run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', source, '-frames:v', '40' if name == 'clean' else '20', *ENCODE, d / f'{name}.mp4')
                self.assertEqual(made.returncode, 0, made.stderr)
            for name, xform in (('still', []), ('zoom', [[0, 1, 1.0, 1.05, 0, 0]])):
                (d / f'{name}.json').write_text(json.dumps(xform))
                result = run(sys.executable, ROOT / 'compose/comp.py', '--video', d / 'clean.mp4', '--rgb', d / 'rgb.mp4', '--alpha', d / 'alpha.mp4', '--xform', d / f'{name}.json',
                             '--f0', '0', '--f1', '20', '--fps', '30', '--size', '270x480', '--centre', '131,150', '--preset', 'ultrafast', '--out', d / f'{name}.mp4')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(counted(d / f'{name}.mp4'), 20)
            self.assertNotEqual((d / 'still.mp4').read_bytes(), (d / 'zoom.mp4').read_bytes())

    def test_skipping_the_warp_on_still_frames_changes_nothing(self):
        # a split screen between two zooms, an odd shift, a shift up, and a gap with neither
        split = [[0, .5, 1.0, 1.05, 0, 0], [.5, .8, 1, 1, 0, 152], [.8, 1.6, 1, 1, 152, 152], [1.6, 1.9, 1, 1, 152, 0], [2.3, 3, 1.02, 1.06, 0, 0]]
        cases = {'split': (split, 0, 80), 'later part': (split, 31, 85), 'odd': ([[.5, 1.5, 1, 1, 31, 31]], 0, 60), 'up': ([[.5, 1.5, 1, 1, -40, -40]], 0, 60),
                 'two shifts': ([[.2, .9, 1, 1, 40, 40], [1.2, 1.8, 1, 1, 96, 96]], 0, 60)}
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)
            for name, source in (('clean', 'testsrc2=s=270x480:r=30000/1001'), ('rgb', 'testsrc=s=270x480:r=30000/1001'), ('alpha', 'color=gray:s=270x480:r=30000/1001')):
                made = run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', source, '-frames:v', '110', *ENCODE, d / f'{name}.mp4')
                self.assertEqual(made.returncode, 0, made.stderr)
            for name, (xform, f0, f1) in cases.items():
                (d / 'x.json').write_text(json.dumps(xform))
                for out, extra in (('quick', []), ('full', ['--warp-all'])):
                    result = run(sys.executable, ROOT / 'compose/comp.py', '--video', d / 'clean.mp4', '--rgb', d / 'rgb.mp4', '--alpha', d / 'alpha.mp4', '--xform', d / 'x.json',
                                 '--f0', f0, '--f1', f1, '--size', '270x480', '--centre', '131,150', '--preset', 'ultrafast', '--out', d / f'{out}.mp4', *extra)
                    self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(counted(d / 'quick.mp4'), f1 - f0)
                self.assertEqual((d / 'quick.mp4').read_bytes(), (d / 'full.mp4').read_bytes(), name)


if __name__ == '__main__':
    unittest.main()
