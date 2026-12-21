"""Upgrade the outdated Homebrew casks that are safe to replace now.

`brew upgrade` upgrades casks with the formulae. For a cask whose uninstall
step names a bundle id it quits the running app and reopens it; for any other
cask it swaps the bundle under the running app. Either way an app in use is
interrupted. So a cask is skipped, with one line saying why, when:

- one of its apps has a running process, or
- its installer needs sudo (a pkg or installer artifact, a sudo uninstall
  script, or an installed bundle that another user such as root owns) and
  there is no terminal to ask for the password.

Run `python -m update.casks` to apply, `--plan` to only print the plan.
"""

import argparse
import json
import logging
import os
import shutil
import subprocess
import sys
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any


__all__ = ['CaskPlan', 'main', 'plan']

log = logging.getLogger('update')

_SUDO_ARTIFACTS = frozenset({'pkg', 'installer'})
_NO_CLEANUP = {'HOMEBREW_NO_INSTALL_CLEANUP': '1'}


@dataclass(frozen=True)
class CaskPlan:
    upgrade: tuple[str, ...]
    skipped: tuple[tuple[str, str], ...]  # (token, reason)


def _apps(cask: Mapping[str, Any]) -> tuple[str, ...]:
    """The bundle names a cask installs, such as `Obsidian.app`.

    Each `app` artifact is `[source]` or `[source, {"target": name}]`; the
    target, when given, is the name the bundle is installed under.
    """
    found: list[str] = []
    for artifact in cask.get('artifacts', ()):
        entries = artifact.get('app')
        if not entries:
            continue
        targets = [entry['target'] for entry in entries if isinstance(entry, Mapping) and 'target' in entry]
        name = targets[0] if targets else entries[0]
        if isinstance(name, str):
            found = [*found, name.rsplit('/', 1)[-1]]
    return tuple(found)


def _needs_sudo(cask: Mapping[str, Any]) -> bool:
    for artifact in cask.get('artifacts', ()):
        if _SUDO_ARTIFACTS & artifact.keys():
            return True
        for step in artifact.get('uninstall', ()):
            script = step.get('script') if isinstance(step, Mapping) else None
            if isinstance(script, Mapping) and script.get('sudo'):
                return True
    return False


def _running(app: str, processes: Sequence[str]) -> bool:
    marker = f'/{app}/Contents/'
    return any(marker in path for path in processes)


def plan(
    casks: Sequence[Mapping[str, Any]], processes: Sequence[str], *, terminal: bool, foreign: Collection[str] = ()
) -> CaskPlan:
    """Split outdated casks (from `brew info --json=v2`) into upgrade and skip.

    ``foreign`` names the installed bundles another user owns: replacing one
    needs sudo whatever the cask's own artifacts say.
    """
    upgrade: list[str] = []
    skipped: list[tuple[str, str]] = []
    for cask in casks:
        token = cask['token']
        apps = _apps(cask)
        running = [app for app in apps if _running(app, processes)]
        sudo = _needs_sudo(cask) or any(app in foreign for app in apps)
        if running and sudo:
            skipped = [
                *skipped,
                (token, f'{", ".join(running)} is running and its installer needs sudo; quit it first'),
            ]
        elif running:
            skipped = [*skipped, (token, f'{", ".join(running)} is running; quit it first')]
        elif sudo and not terminal:
            skipped = [*skipped, (token, 'its installer needs sudo and there is no terminal to ask on')]
        else:
            upgrade = [*upgrade, token]
    return CaskPlan(tuple(upgrade), tuple(skipped))


def _exe(name: str) -> str:
    found = shutil.which(name)
    if found is None:
        raise FileNotFoundError(f'{name} is not on PATH')
    return found


def _brew_json(*args: str) -> Any:
    done = subprocess.run([_exe('brew'), *args], capture_output=True, text=True, check=True)
    return json.loads(done.stdout)


def _outdated() -> list[Mapping[str, Any]]:
    tokens = [cask['name'] for cask in _brew_json('outdated', '--cask', '--json=v2')['casks']]
    if not tokens:
        return []
    return list(_brew_json('info', '--cask', '--json=v2', *tokens)['casks'])


def _processes() -> list[str]:
    done = subprocess.run([_exe('ps'), '-axo', 'comm='], capture_output=True, text=True, check=True)
    return done.stdout.splitlines()


def _foreign(casks: Sequence[Mapping[str, Any]], root: Path = Path('/Applications')) -> frozenset[str]:
    """Installed bundles of these casks that another user owns."""
    names = {app for cask in casks for app in _apps(cask)}
    me = Path.home().stat().st_uid  # the owner of the home folder is the user running this
    return frozenset(name for name in names if (root / name).exists() and (root / name).stat().st_uid != me)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog='update.casks', description='Upgrade casks that are safe to replace.')
    parser.add_argument('--plan', action='store_true', help='print the plan and change nothing')
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format='%(message)s', stream=sys.stdout)
    try:
        outdated = _outdated()
        cask_plan = plan(outdated, _processes(), terminal=sys.stdin.isatty(), foreign=_foreign(outdated))
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError) as err:
        log.error('Could not read the outdated casks: %s', err)
        return 1
    for token, reason in cask_plan.skipped:
        log.info('skip %s: %s. Later: brew upgrade --cask %s', token, reason, token)
    if not cask_plan.upgrade:
        log.info('No cask to upgrade now.')
        return 0
    log.info('%s: %s', 'would upgrade' if args.plan else 'upgrading', ' '.join(cask_plan.upgrade))
    if args.plan:
        return 0
    sys.stdout.flush()
    try:
        command = [_exe('brew'), 'upgrade', '--cask', *cask_plan.upgrade]
    except FileNotFoundError as err:
        log.error('%s', err)
        return 1
    return subprocess.run(command, env={**os.environ, **_NO_CLEANUP}, check=False).returncode


if __name__ == '__main__':
    raise SystemExit(main())
