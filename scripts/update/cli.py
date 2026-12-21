"""Command line entry: `python -m update.cli [--check] [--yes]`."""

import argparse
import io
import logging
import os
import shutil
import signal
import sys
from datetime import UTC, datetime
from pathlib import Path

from update.errors import LockHeldError, UpdateError
from update.lock import process_alive
from update.managers import managers_for
from update.model import Machine
from update.orchestrator import Deps, Options, run
from update.runner import SubprocessRunner
from update.verify import verifications_for


__all__ = ['main']

log = logging.getLogger('update')

EXIT_FAILED = 1
EXIT_LOCKED = 3
EXIT_INTERRUPTED = 130

_PLATFORMS = {'win32': 'windows', 'darwin': 'macos'}
_STATE_FOLDER = 'dotfiles-update'


def _state_dir(home: Path, platform: str) -> Path:
    """A folder outside the repo for the lock and the backups."""
    if platform == 'windows':
        return Path(os.environ.get('LOCALAPPDATA', home / 'AppData' / 'Local')) / _STATE_FOLDER
    return Path(os.environ.get('XDG_STATE_HOME', home / '.local' / 'state')) / _STATE_FOLDER


def _machine() -> Machine:
    home = Path.home()
    platform = _PLATFORMS.get(sys.platform, 'linux')
    return Machine(
        platform=platform,
        home=home,
        repo=Path(__file__).resolve().parents[2],
        agents_repo=home / '.dotfiles-agents',
        state_dir=_state_dir(home, platform),
        which=shutil.which,
    )


def _now() -> datetime:
    """Local time with its zone, for the lock and the backup folder name."""
    return datetime.now(UTC).astimezone()


def _confirm(question: str) -> bool:
    """Ask once. Without a terminal there is nobody to ask, so the answer is no."""
    if sys.stdin is None or sys.stdin.closed or not sys.stdin.isatty():
        log.info('\nNo terminal to ask on. Pass --yes to apply without asking.')
        return False
    try:
        answer = input(question)
    except EOFError:
        return False
    return answer.strip().lower() in {'y', 'yes'}


def _options(argv: list[str] | None) -> Options:
    parser = argparse.ArgumentParser(prog='update', description='Check, then update every manager.')
    parser.add_argument('--check', action='store_true', help='stop after the summary')
    parser.add_argument('--yes', action='store_true', help='apply without asking')
    args = parser.parse_args(argv)
    return Options(check_only=args.check, assume_yes=args.yes)


def main(argv: list[str] | None = None) -> int:
    options = _options(argv)
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(errors='replace')
    logging.basicConfig(level=logging.INFO, format='%(message)s', stream=sys.stdout)
    # A polite kill unwinds like Ctrl+C, so the lock is released.
    signal.signal(signal.SIGTERM, signal.default_int_handler)
    machine = _machine()
    deps = Deps(
        machine=machine,
        managers=managers_for(machine),
        verifications=verifications_for(machine),
        runner=SubprocessRunner(shutil.which),
        clock=_now,
        confirm=_confirm,
        probe=process_alive,
        pid=os.getpid(),
    )
    try:
        run(options, deps)
    except LockHeldError as err:
        log.error('%s', err)
        return EXIT_LOCKED
    except UpdateError as err:
        log.error('\nFAILED: %s', err)
        return EXIT_FAILED
    except KeyboardInterrupt:
        log.error('\nInterrupted. The lock was released; any backup was kept.')
        return EXIT_INTERRUPTED
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
