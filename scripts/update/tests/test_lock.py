import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

from update.errors import LockHeldError
from update.lock import LockOwner, hold_lock, process_alive


def test_own_process_is_alive() -> None:
    assert process_alive(os.getpid(), time.time())


def test_finished_process_is_not_alive() -> None:
    child = subprocess.Popen([sys.executable, '-c', 'pass'])
    child.wait()
    assert not process_alive(child.pid, time.time())


def test_probe_does_not_signal_the_target() -> None:
    """os.kill(pid, 0) is CTRL_C_EVENT on Windows; the probe must leave the child running."""
    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)'])
    try:
        assert process_alive(child.pid, time.time())
        time.sleep(0.5)
        assert child.poll() is None
    finally:
        child.kill()
        child.wait()


@pytest.mark.skipif(sys.platform != 'win32', reason='creation time is only read on Windows')
def test_reused_pid_counts_as_dead() -> None:
    long_ago = time.time() - 86_400
    assert not process_alive(os.getpid(), long_ago)


def test_unreadable_lock_is_reported_not_cleared(tmp_path: Path) -> None:
    path = tmp_path / 'update.lock'
    path.write_text('not json', encoding='utf-8')
    owner = LockOwner(1, 1.0, 'check')
    with pytest.raises(LockHeldError, match='unreadable'), hold_lock(path, owner, lambda _pid, _started: False):
        pass
    assert path.exists()


def test_lock_is_released_when_the_block_raises(tmp_path: Path) -> None:
    path = tmp_path / 'update.lock'
    owner = LockOwner(1, 1.0, 'check')
    held: list[bool] = []

    def fail_inside() -> None:
        with hold_lock(path, owner, lambda _pid, _started: True):
            held.append(path.exists())
            raise RuntimeError

    with pytest.raises(RuntimeError):
        fail_inside()
    assert held == [True]
    assert not path.exists()
    assert list(tmp_path.iterdir()) == []
