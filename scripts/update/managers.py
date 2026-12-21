"""The managers as data, in apply order.

What each real command does was read from its own help on 2026-12-21:

- `mise self-update` replaces the mise binary in place; no old copy is kept.
- `mise upgrade` removes the version it upgraded from after a grace period.
  `--no-prune` keeps it and does not schedule its removal.
- `mise prune --tools` deletes only versions that no tracked config file and no
  tool stub selects, and keeps a version a running process was started from.
  mise tracks every config it has loaded, so a version a project pins stays.
- `rustup update stable` and `cargo install-update --all` replace in place and
  touch no other toolchain or version, so neither has a cleanup step.
- `uv tool upgrade --all` rebuilds each tool's environment in place.
- `scoop update --all` keeps the prior version folder of each app until
  `scoop cleanup`. Scoop often exits 0 when an app fails; `scoop status`, which
  the next check runs, is what shows it.
- `brew upgrade` runs `brew cleanup` by itself unless
  HOMEBREW_NO_INSTALL_CLEANUP is set. It also upgrades casks, quitting or
  replacing apps that are running, so apply upgrades formulae with
  `--formula` and hands casks to update.casks.
- `mise version` prints "available" only on a terminal; `--json` always
  carries the latest release.

Check and index refresh: `scoop update` updates Scoop itself as well as the
buckets, so check does not run it. `scoop status` fetches the remote state and
says when Scoop or a bucket is behind; apply runs `scoop update` first.
`brew update` only refreshes Homebrew's own Git checkouts, and `brew outdated`
is blind without it, so check runs it. The apt index needs sudo, so check reads
the index as it is.
"""

import json
import re
import sys
from collections.abc import Callable
from pathlib import Path

from update.model import Check, Command, CommandResult, Machine, Manager


__all__ = ['managers_for']

Pending = Callable[[CommandResult], bool]

_UPDATES_EXIT_CODE = 100  # rustup check and dnf check-update
_RELEASE_LINE_TOOLS = ('python', 'node', 'go')


def _never(_result: CommandResult) -> bool:
    return False


def _has_output(result: CommandResult) -> bool:
    return bool(result.output.strip())


def _matches(pattern: str) -> Pending:
    return lambda result: re.search(pattern, result.output) is not None


def _unless(pattern: str) -> Pending:
    """Pending when there is output and it does not match the idle pattern."""
    return lambda result: _has_output(result) and re.search(pattern, result.output) is None


def _exit_is(code: int) -> Pending:
    return lambda result: result.code == code


def _absent(machine: Machine, *executables: str) -> str | None:
    gone = [name for name in executables if machine.which(name) is None]
    return f'{", ".join(gone)} not on PATH' if gone else None


def _mise_behind(result: CommandResult) -> bool:
    """`mise version --json` names the latest release; plain `mise version` says
    "available" only on a terminal, so a captured check never saw it."""
    try:
        found = json.loads(result.output)
        current, latest = str(found['version']).split()[0], found.get('latest')
    except (ValueError, KeyError, TypeError, IndexError):
        return True  # unreadable is not current
    return bool(latest) and latest != current


def _mise_self(machine: Machine) -> Manager:
    return Manager(
        name='mise',
        checks=(Check(Command(('mise', 'version', '--json')), _mise_behind),),
        apply=(Command(('mise', 'self-update', '--yes')),),
        missing=_absent(machine, 'mise'),
    )


def _mise_tools(machine: Machine) -> Manager:
    lines = Command(('mise', 'outdated', '--bump', *_RELEASE_LINE_TOOLS), cwd=machine.repo)
    return Manager(
        name='mise tools',
        checks=(
            Check(Command(('mise', 'outdated'), cwd=machine.repo), _unless(r'All tools are up to date')),
            Check(lines, _never, note='newer release lines (never applied; edit common/mise/config.toml)'),
        ),
        apply=(Command(('mise', 'upgrade', '--no-prune'), cwd=machine.repo),),
        cleanup=(Command(('mise', 'prune', '--tools', '--yes'), cwd=machine.repo),),
        missing=_absent(machine, 'mise'),
    )


def _rust(machine: Machine) -> Manager:
    check = Command(('rustup', 'check'), ok_codes=(0, _UPDATES_EXIT_CODE))
    return Manager(
        name='rust',
        checks=(Check(check, _exit_is(_UPDATES_EXIT_CODE)),),
        apply=(Command(('rustup', 'update', 'stable')),),
        missing=_absent(machine, 'rustup'),
    )


def _cargo_tools(machine: Machine) -> Manager:
    return Manager(
        name='cargo tools',
        checks=(Check(Command(('cargo', 'install-update', '--list')), _matches(r'\bYes\b')),),
        apply=(Command(('cargo', 'install-update', '--all')),),
        missing=_absent(machine, 'cargo', 'cargo-install-update'),
    )


def _uv_tools(machine: Machine) -> Manager:
    return Manager(
        name='uv tools',
        checks=(Check(Command(('uv', 'tool', 'list', '--outdated')), _unless(r'No tools installed')),),
        apply=(Command(('uv', 'tool', 'upgrade', '--all')),),
        missing=_absent(machine, 'uv'),
    )


def _git_bash(machine: Machine) -> str | None:
    """Git Bash on Windows. A bare `bash` there can be the WSL launcher in System32."""
    git = machine.which('git')
    roots = list(Path(git).parents[:3]) if git else []
    roots.append(machine.home / 'scoop' / 'apps' / 'git' / 'current')
    for root in roots:
        # bin/bash.exe sets up the MSYS PATH; usr/bin/bash.exe alone has no coreutils on it.
        candidate = root / 'bin' / 'bash.exe'
        if candidate.is_file() and (root / 'usr' / 'bin' / 'bash.exe').is_file():
            return str(candidate)
    return None


def _agents(machine: Machine) -> Manager:
    script = machine.agents_repo / 'bin' / 'agent-update'
    bash = _git_bash(machine) if machine.platform == 'windows' else machine.which('bash')
    if not script.is_file():
        return Manager(name='agents', missing=f'{script} not found')
    if bash is None:
        return Manager(name='agents', missing='bash not found')
    report = Command((bash, 'bin/agent-update'), cwd=machine.agents_repo)
    return Manager(
        name='agents',
        checks=(Check(report, _matches(r'to apply')),),
        apply=(Command((bash, 'bin/agent-update', '--apply'), cwd=machine.agents_repo),),
    )


def _scoop(machine: Machine) -> Manager:
    return Manager(
        name='scoop',
        checks=(Check(Command(('scoop', 'status')), _unless(r'Everything is ok')),),
        apply=(Command(('scoop', 'update')), Command(('scoop', 'update', '--all'))),
        cleanup=(Command(('scoop', 'cleanup', '--all')),),
        missing=_absent(machine, 'scoop'),
    )


def _homebrew(machine: Machine) -> Manager:
    """Formulae in one step; casks through update.casks, which leaves running apps alone."""
    keep_old = (('HOMEBREW_NO_INSTALL_CLEANUP', '1'),)
    scripts = machine.repo / 'scripts'
    casks = (sys.executable, '-m', 'update.casks')
    return Manager(
        name='homebrew',
        checks=(
            Check(Command(('brew', 'update', '--quiet')), _never, note='index refresh'),
            Check(Command(('brew', 'outdated')), _has_output),
            Check(Command((*casks, '--plan'), cwd=scripts), _never, note='casks: what apply would skip'),
        ),
        apply=(Command(('brew', 'upgrade', '--formula'), env=keep_old), Command(casks, cwd=scripts, env=keep_old)),
        cleanup=(Command(('brew', 'cleanup')),),
        missing=_absent(machine, 'brew'),
    )


def _linux_packages(machine: Machine) -> Manager:
    """The distro manager. It keeps no old versions, so there is no cleanup."""
    if machine.which('apt-get'):
        return Manager(
            name='apt',
            checks=(Check(Command(('apt', 'list', '--upgradable')), _matches(r'upgradable from')),),
            apply=(Command(('sudo', 'apt-get', 'update')), Command(('sudo', 'apt-get', 'upgrade'))),
        )
    if machine.which('dnf'):
        check = Command(('dnf', 'check-update'), ok_codes=(0, _UPDATES_EXIT_CODE))
        return Manager(
            name='dnf',
            checks=(Check(check, _exit_is(_UPDATES_EXIT_CODE)),),
            apply=(Command(('sudo', 'dnf', 'upgrade')),),
        )
    if machine.which('pacman'):
        return Manager(
            name='pacman',
            checks=(Check(Command(('pacman', '-Qu'), ok_codes=(0, 1)), _has_output),),
            apply=(Command(('sudo', 'pacman', '-Syu')),),
        )
    return Manager(name='linux packages', missing='no apt-get, dnf or pacman on PATH')


_PLATFORM_MANAGER: dict[str, Callable[[Machine], Manager]] = {
    'windows': _scoop,
    'macos': _homebrew,
    'linux': _linux_packages,
}


def managers_for(machine: Machine) -> tuple[Manager, ...]:
    """Every manager for this machine, in the order apply runs them."""
    shared = (_mise_self, _mise_tools, _rust, _cargo_tools, _uv_tools, _agents)
    return (*(build(machine) for build in shared), _PLATFORM_MANAGER[machine.platform](machine))
