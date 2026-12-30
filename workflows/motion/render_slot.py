"""How Reel Kit runs a Remotion render: how many frames at once, and never two renders together.

    REEL_CONCURRENCY=N   frames drawn at once, held to the cores Remotion can use
    REEL_RENDER_LOCK=0   do not wait for another Reel Kit render on this computer
"""
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys
import time

try:
    import fcntl
except ImportError:
    fcntl = None
try:
    import msvcrt
except ImportError:
    msvcrt = None

# Measured in VALIDATION.md, "Render concurrency".
FILM = 2
PREVIEW = 3  # quarter-size gallery clips, where drawing a frame is cheap


def cores():
    """The limit Remotion applies, the lower of Node's count and nproc: it refuses to start above it."""
    counts = []
    for command in (['node', '-p', "require('os').availableParallelism()"], ['nproc']):
        try:
            counts.append(int(subprocess.run(command, capture_output=True, text=True, timeout=20).stdout))
        except (OSError, ValueError, subprocess.SubprocessError):
            pass  # macOS and Windows have no nproc
    return max(1, min(counts, default=os.cpu_count() or 1))


def concurrency(default=FILM):
    asked = os.environ.get('REEL_CONCURRENCY', '').strip()
    if asked and not (asked.isdigit() and int(asked) > 0):
        raise ValueError('REEL_CONCURRENCY must be a whole number of 1 or more.')
    return min(int(asked) if asked else default, cores())


def lock_path():
    # The home folder rather than TMPDIR, which can differ between two terminals or assistants.
    return Path.home() / '.cache/reel-kit/render.lock'


def _take(handle):
    """True once this process holds the lock, False while another one does."""
    try:
        if fcntl:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        else:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        return True
    except (BlockingIOError, PermissionError):
        return False


@contextmanager
def one_render():
    """Wait for any other render, then hold the slot. Yields extra subprocess arguments for the render command.

    The system releases the lock when its holders exit, so a crash never leaves it stuck. Where a lock is not
    available the render still runs, with a note.
    """
    if os.environ.get('REEL_RENDER_LOCK') == '0' or not (fcntl or msvcrt):
        yield {}
        return
    handle = None
    try:
        path = lock_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        handle = open(path, 'a+b')
        waiting = False
        while not _take(handle):
            if not waiting:
                print('Another Reel Kit render is running; waiting for it to finish.', file=sys.stderr, flush=True)
                waiting = True
            time.sleep(1)
    except (OSError, RuntimeError) as error:
        print(f'Rendering without the one-at-a-time lock: {error}', file=sys.stderr, flush=True)
        if handle:
            handle.close()
        handle = None
    if handle is None:
        yield {}
        return
    try:
        # On macOS and Linux the render command shares the lock, so it stays held if only this process is killed.
        yield {'pass_fds': (handle.fileno(),)} if fcntl else {}
    finally:
        if not fcntl:
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        handle.close()
