"""Render sizing and the one-render-at-a-time lock."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
MOTION = ROOT / 'workflows/motion'
sys.path.insert(0, str(MOTION))
import production
import render_slot

HOLD = ('import sys,subprocess;sys.path.insert(0,sys.argv[1]);import render_slot\n'
        'with render_slot.one_render() as slot:\n'
        ' p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"],**slot);print(p.pid,flush=True);p.wait()\n')


class ConcurrencyTest(unittest.TestCase):
    def asked(self, value, cores=8):
        with mock.patch.dict(os.environ, {'REEL_CONCURRENCY': value}), mock.patch.object(render_slot, 'cores', lambda: cores):
            return render_slot.concurrency()

    def test_default_override_and_core_limit(self):
        self.assertEqual(self.asked(''), render_slot.FILM)
        self.assertEqual(self.asked('', cores=1), 1)
        self.assertEqual(self.asked('2'), 2)
        self.assertEqual(self.asked('99'), 8)
        for bad in ('0', '-1', 'fast'):
            with self.assertRaises(ValueError):
                self.asked(bad)

    def test_cores_without_node_or_nproc(self):
        with mock.patch.object(render_slot.subprocess, 'run', side_effect=FileNotFoundError):
            self.assertGreaterEqual(render_slot.cores(), 1)


class LockTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        env = {'HOME': self.temp.name, 'USERPROFILE': self.temp.name}
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        os.environ.pop('REEL_RENDER_LOCK', None)

    def free(self):
        handle = open(render_slot.lock_path(), 'a+b')
        try:
            return render_slot._take(handle)
        finally:
            handle.close()

    def holder(self):
        process = subprocess.Popen([sys.executable, '-c', HOLD, str(MOTION)], stdout=subprocess.PIPE, text=True)
        self.addCleanup(process.stdout.close)
        return process, int(process.stdout.readline())

    def test_held_during_a_render_and_released_after_success_or_failure(self):
        with render_slot.one_render():
            self.assertFalse(self.free())
        self.assertTrue(self.free())
        with self.assertRaises(RuntimeError):
            with render_slot.one_render():
                raise RuntimeError('render failed')
        self.assertTrue(self.free())

    @unittest.skipUnless(render_slot.fcntl, 'the render command shares the lock on macOS and Linux')
    def test_crash_keeps_the_slot_until_the_render_itself_ends(self):
        process, child = self.holder()
        process.kill()
        process.wait()
        self.assertFalse(self.free())
        os.kill(child, signal.SIGKILL)
        deadline = time.time() + 5
        while not self.free():
            self.assertLess(time.time(), deadline, 'lock left behind after a crash')
            time.sleep(.05)

    def test_second_render_waits(self):
        real, tries = render_slot._take, []

        def take(handle):
            tries.append(1)
            return len(tries) > 2 and real(handle)
        with mock.patch.object(render_slot, '_take', take), mock.patch.object(render_slot.time, 'sleep') as sleep:
            with render_slot.one_render():
                self.assertEqual(sleep.call_count, 2)

    def test_render_continues_where_no_lock_is_possible(self):
        with mock.patch.object(render_slot, 'fcntl', None), mock.patch.object(render_slot, 'msvcrt', None):
            with render_slot.one_render() as slot:
                self.assertEqual(slot, {})
        blocked = Path(self.temp.name) / 'file'
        blocked.write_text('')
        with mock.patch.object(render_slot, 'lock_path', lambda: blocked / 'render.lock'):
            with render_slot.one_render() as slot:
                self.assertEqual(slot, {})

    def test_windows_branch_locks_one_byte_and_unlocks_it(self):
        fake = mock.Mock(LK_NBLCK=1, LK_UNLCK=0)
        with mock.patch.object(render_slot, 'fcntl', None), mock.patch.object(render_slot, 'msvcrt', fake):
            with render_slot.one_render() as slot:
                self.assertEqual(slot, {})
        self.assertEqual([call.args[1:] for call in fake.locking.call_args_list], [(1, 1), (0, 1)])


class FramesTest(unittest.TestCase):
    def test_vendored_script_gets_settings_from_outside_and_user_values_win(self):
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(production, 'run') as run, \
                mock.patch.object(production, 'one_render') as slot, mock.patch.dict(os.environ):
            slot.return_value.__enter__.return_value = {}
            for name in ('CINETIC_GL', 'CINETIC_CONCURRENCY', 'REEL_CONCURRENCY'):
                os.environ.pop(name, None)
            script = Path(temp) / 'scripts/frames.mjs'
            script.parent.mkdir()
            script.write_text('')
            production.frames(temp, ['render', '--range', '0-9'])
            self.assertEqual(run.call_args.kwargs['env']['CINETIC_GL'], 'angle')
            self.assertEqual(slot.call_count, 1)
            os.environ.update(CINETIC_GL='swangle', CINETIC_CONCURRENCY='1')
            production.frames(temp, ['check', 'out/main.mp4'])
            env = run.call_args.kwargs['env']
            self.assertEqual((env['CINETIC_GL'], env['CINETIC_CONCURRENCY']), ('swangle', '1'))
            self.assertEqual(slot.call_count, 1)


if __name__ == '__main__':
    unittest.main()
