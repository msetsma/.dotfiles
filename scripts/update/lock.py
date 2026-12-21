"""The single update lock, and a liveness probe that is safe on Windows.

The lock is a file holding the owner's pid and start time. It is created with a
hard link, which fails when the file exists, so its content is always complete.
A lock whose owner is dead (killed, crashed, power loss) is stale and cleared.
"""

import ctypes
import json
import logging
import os
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path

from update.errors import LockHeldError


__all__ = ['LockOwner', 'Probe', 'hold_lock', 'process_alive']

log = logging.getLogger('update')

# (pid, time the lock was taken) -> the process that took the lock still runs.
Probe = Callable[[int, float], bool]

_ATTEMPTS = 3
# A pid whose process was created later than the lock (plus clock slack) was reused.
_REUSE_SLACK_SECONDS = 2.0


@dataclass(frozen=True)
class LockOwner:
    pid: int
    started: float  # epoch seconds
    purpose: str


if sys.platform == 'win32':
    from ctypes import wintypes

    _QUERY_LIMITED_INFORMATION = 0x1000
    _ERROR_ACCESS_DENIED = 5
    _STILL_ACTIVE = 259
    _FILETIME_TICKS_PER_SECOND = 10_000_000
    _FILETIME_EPOCH_OFFSET = 11_644_473_600  # seconds from 1601 to 1970

    def _kernel32() -> ctypes.WinDLL:
        dll = ctypes.WinDLL('kernel32', use_last_error=True)
        dll.OpenProcess.restype = wintypes.HANDLE
        dll.OpenProcess.argtypes = (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD)
        dll.GetExitCodeProcess.argtypes = (wintypes.HANDLE, wintypes.LPDWORD)
        times = ctypes.POINTER(wintypes.FILETIME)
        dll.GetProcessTimes.argtypes = (wintypes.HANDLE, times, times, times, times)
        dll.CloseHandle.argtypes = (wintypes.HANDLE,)
        return dll

    def _created_at(dll: ctypes.WinDLL, handle: int) -> float:
        created, exited, kernel, user = (wintypes.FILETIME() for _ in range(4))
        refs = [ctypes.byref(item) for item in (created, exited, kernel, user)]
        if not dll.GetProcessTimes(handle, *refs):
            return 0.0
        ticks = (created.dwHighDateTime << 32) | created.dwLowDateTime
        return ticks / _FILETIME_TICKS_PER_SECOND - _FILETIME_EPOCH_OFFSET

    def process_alive(pid: int, not_after: float) -> bool:
        """True when `pid` runs and was created no later than `not_after`.

        os.kill(pid, 0) must not be used here: on Windows signal 0 is
        CTRL_C_EVENT, which interrupts the target's console group. This opens
        the process read-only and asks for its exit code and creation time.
        """
        dll = _kernel32()
        handle = dll.OpenProcess(_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            # Access denied means the pid exists but belongs to a protected process.
            return ctypes.get_last_error() == _ERROR_ACCESS_DENIED
        try:
            code = wintypes.DWORD()
            if not dll.GetExitCodeProcess(handle, ctypes.byref(code)):
                return False
            if code.value != _STILL_ACTIVE:
                return False
            return _created_at(dll, handle) <= not_after + _REUSE_SLACK_SECONDS
        finally:
            dll.CloseHandle(handle)

else:

    def process_alive(pid: int, not_after: float) -> bool:
        """True when `pid` runs. `not_after` is only used on Windows."""
        del not_after
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        return True


def _try_create(path: Path, owner: LockOwner) -> bool:
    path.parent.mkdir(parents=True, exist_ok=True)
    draft = path.with_name(f'{path.name}.{owner.pid}.tmp')
    draft.write_text(json.dumps(asdict(owner)), encoding='utf-8')
    try:
        os.link(draft, path)
    except FileExistsError:
        return False
    finally:
        draft.unlink()
    return True


def _read(path: Path) -> LockOwner | None:
    """The lock's owner, or None when the lock went away while we looked."""
    try:
        raw = json.loads(path.read_text(encoding='utf-8'))
        return LockOwner(int(raw['pid']), float(raw['started']), str(raw['purpose']))
    except FileNotFoundError:
        return None
    except (ValueError, KeyError, TypeError) as err:
        raise LockHeldError(f'The update lock {path} is unreadable. If no update is running, delete it.') from err


def _acquire(path: Path, owner: LockOwner, probe: Probe) -> None:
    for _ in range(_ATTEMPTS):
        if _try_create(path, owner):
            return
        holder = _read(path)
        if holder is None:
            continue
        if probe(holder.pid, holder.started):
            raise LockHeldError(
                f'Another {holder.purpose} is running (pid {holder.pid}). Wait for it to finish. Lock: {path}'
            )
        log.warning('Clearing a stale lock left by dead process %d.', holder.pid)
        path.unlink(missing_ok=True)
    raise LockHeldError(f'Could not take the update lock {path}.')


@contextmanager
def hold_lock(path: Path, owner: LockOwner, probe: Probe) -> Iterator[None]:
    """Hold the lock for the block. Released on success, error and interrupt."""
    _acquire(path, owner, probe)
    try:
        yield
    finally:
        if _read(path) == owner:
            path.unlink(missing_ok=True)
