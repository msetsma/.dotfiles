"""Put the real mise tool folders on the Windows user PATH, ahead of the shims.

Every mise shim starts mise to look up the tool again, which costs about 0.2 s
per launch on Windows. A program found directly on PATH costs nothing extra, and
every terminal, editor and agent inherits the user PATH.

- Each folder goes in through mise's `global` link where that path is stable,
  so an upgrade does not change it.
- Some archives keep a version in an inner folder (`bat-v0.27.0-...`). Those
  entries change on upgrade, so `mise run update` and `mise run tools` rerun this.
- The shims folder moves to the end. It still serves tools that only a project
  selects, and programs started before an upgrade.

A direct program is always the global version. In a project that pins another
one, use `mise run` or `mise exec`.

Run `python -m update.winpath` to print the plan, `--apply` to write it.
"""

import argparse
import logging
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PureWindowsPath


if sys.platform == 'win32':
    import ctypes
    import winreg

__all__ = ['PathPlan', 'main', 'plan', 'stable']

log = logging.getLogger('update')

_VERSION = re.compile(r'\d+\.\d+')
_MIN_INSTALL_PARTS = 2  # <tool>\<version>


@dataclass(frozen=True)
class PathPlan:
    before: tuple[str, ...]
    after: tuple[str, ...]

    @property
    def changed(self) -> bool:
        return self.before != self.after

    @property
    def added(self) -> tuple[str, ...]:
        return tuple(entry for entry in self.after if entry not in self.before)

    @property
    def removed(self) -> tuple[str, ...]:
        return tuple(entry for entry in self.before if entry not in self.after)


def _under(entry: str, folder: PureWindowsPath) -> bool:
    return PureWindowsPath(entry).is_relative_to(folder)


def stable(entry: str, installs: PureWindowsPath, exists: Callable[[str], bool]) -> str:
    """`entry` through mise's `global` link, or its own path when that would not outlive an upgrade."""
    parts = PureWindowsPath(entry).relative_to(installs).parts
    if len(parts) < _MIN_INSTALL_PARTS:
        return entry
    tool, _version, *inner = parts
    if any(_VERSION.search(part) for part in inner):
        return str(PureWindowsPath(entry))
    linked = str(installs.joinpath(tool, 'global', *inner))
    return linked if exists(linked) else entry


def plan(current: str, tool_dirs: Sequence[str], data: PureWindowsPath, exists: Callable[[str], bool]) -> PathPlan:
    """Tool folders first, everything else in its present order, shims last."""
    installs, shims = data / 'installs', data / 'shims'
    before = tuple(entry for entry in current.split(';') if entry)
    tools = [stable(entry, installs, exists) for entry in tool_dirs if _under(entry, installs) and exists(entry)]
    if not tools:
        raise ValueError('mise reported no installed tool folders; PATH was left alone')
    kept = [entry for entry in before if not _under(entry, installs) and PureWindowsPath(entry) != shims]
    return PathPlan(before, (*dict.fromkeys(tools), *kept, str(shims)))


def _tool_dirs() -> list[str]:
    """The global tools' folders. Run from home, so no project config applies."""
    mise = shutil.which('mise')
    if mise is None:
        raise FileNotFoundError('mise is not on PATH')
    done = subprocess.run([mise, 'bin-paths'], cwd=Path.home(), capture_output=True, text=True, check=True)
    return [line.strip() for line in done.stdout.splitlines() if line.strip()]


def _read_user_path() -> tuple[str, int]:
    """The stored value, unexpanded, and its registry type."""
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as key:
        value, kind = winreg.QueryValueEx(key, 'Path')
    return str(value), kind


def _write_user_path(value: str, kind: int) -> None:
    """Store PATH and tell running programs such as Explorer to reread it."""
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment', 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, 'Path', 0, kind, value)
    everyone, setting_change, abort_if_hung, timeout_ms = 0xFFFF, 0x001A, 0x0002, 1000
    ctypes.windll.user32.SendMessageTimeoutW(
        everyone, setting_change, 0, 'Environment', abort_if_hung, timeout_ms, None
    )


def _back_up(value: str, local: Path) -> Path:
    folder = local / 'dotfiles-update' / 'path-backups'
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f'{datetime.now().astimezone():%Y%m%d-%H%M%S-%f}.txt'
    target.write_text(value, encoding='utf-8')
    return target


def _show(found: PathPlan) -> None:
    for title, entries in (('add', found.added), ('remove', found.removed)):
        for entry in entries:
            log.info('%s: %s', title, entry)
    log.info('\nNew user PATH, in order:')
    for number, entry in enumerate(found.after, start=1):
        log.info('%3d  %s', number, entry)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog='update.winpath', description='Put real mise tool folders on PATH.')
    parser.add_argument('--apply', action='store_true', help='write the user PATH; without it, only print the plan')
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format='%(message)s', stream=sys.stdout)
    if sys.platform != 'win32':
        log.info('Only Windows needs this.')
        return 0
    local = Path(os.environ['LOCALAPPDATA'])
    data = PureWindowsPath(os.environ.get('MISE_DATA_DIR', local / 'mise'))
    try:
        current, kind = _read_user_path()
        found = plan(current, _tool_dirs(), data, os.path.isdir)
        if not found.changed:
            log.info('User PATH is already up to date.')
            return 0
        _show(found)
        if not args.apply:
            log.info('\nNothing was changed. Apply with: mise run path-apply')
            return 0
        log.info('\nOld PATH saved to %s', _back_up(current, local))
        _write_user_path(';'.join(found.after), kind)
    except (OSError, subprocess.CalledProcessError, ValueError) as err:
        log.error('Could not update PATH: %s', err)
        return 1
    log.info('User PATH updated. Restart terminals and apps to pick it up.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
