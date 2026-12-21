import sys
from collections.abc import Callable
from pathlib import Path

import pytest

from update.managers import managers_for
from update.model import CommandResult, Manager
from update.orchestrator import Options, run
from update.tests.support import RecordingRunner, deps, machine


SHARED = ['mise', 'mise tools', 'rust', 'cargo tools', 'uv tools', 'agents']
# Leading words of every command check may run. None installs, upgrades or removes a tool.
READ_ONLY = {
    'mise version --json',
    'mise outdated',
    'rustup check',
    'cargo install-update --list',
    'uv tool list --outdated',
    'bash bin/agent-update',
    'scoop status',
    'brew update --quiet',
    'brew outdated',
    'python -m update.casks --plan',
    'apt list --upgradable',
}


def with_agents(root: Path, platform: str) -> Path:
    """A machine folder that has the agents repo and, on Windows, Git Bash."""
    script = root / 'home' / '.dotfiles-agents' / 'bin' / 'agent-update'
    script.parent.mkdir(parents=True)
    script.touch()
    if platform == 'windows':
        for part in ('bin', 'usr/bin', 'cmd'):
            (root / 'Git' / part).mkdir(parents=True)
        (root / 'Git' / 'bin' / 'bash.exe').touch()
        (root / 'Git' / 'usr' / 'bin' / 'bash.exe').touch()
    return root


def which_for(root: Path, absent: tuple[str, ...] = ()) -> Callable[[str], str | None]:
    def which(name: str) -> str | None:
        if name in absent:
            return None
        return str(root / 'Git' / 'cmd' / 'git.exe') if name == 'git' else f'/bin/{name}'

    return which


def build(root: Path, platform: str, absent: tuple[str, ...] = ()) -> tuple[Manager, ...]:
    with_agents(root, platform)
    return managers_for(machine(root, platform, which_for(root, absent)))


@pytest.mark.parametrize(('platform', 'last'), [('windows', 'scoop'), ('macos', 'homebrew'), ('linux', 'apt')])
def test_apply_order_per_platform(tmp_path: Path, platform: str, last: str) -> None:
    managers = build(tmp_path, platform)
    assert [manager.name for manager in managers] == [*SHARED, last]
    assert [manager.missing for manager in managers] == [None] * 7


def test_linux_falls_back_to_dnf_then_pacman(tmp_path: Path) -> None:
    assert build(tmp_path / 'a', 'linux', absent=('apt-get',))[-1].name == 'dnf'
    assert build(tmp_path / 'b', 'linux', absent=('apt-get', 'dnf'))[-1].name == 'pacman'
    assert build(tmp_path / 'c', 'linux', absent=('apt-get', 'dnf', 'pacman'))[-1].missing


@pytest.mark.parametrize('platform', ['windows', 'macos', 'linux'])
def test_check_commands_are_read_only(tmp_path: Path, platform: str) -> None:
    for manager in build(tmp_path, platform):
        for check in manager.checks:
            program = 'python' if check.command.argv[0] == sys.executable else Path(check.command.argv[0]).stem
            text = check.command.text().replace(check.command.argv[0], program, 1)
            assert any(text.startswith(allowed) for allowed in READ_ONLY), text


def test_apply_turns_off_each_managers_own_cleanup(tmp_path: Path) -> None:
    windows = {manager.name: manager for manager in build(tmp_path / 'w', 'windows')}
    mac = {manager.name: manager for manager in build(tmp_path / 'm', 'macos')}
    assert windows['mise tools'].apply[0].argv == ('mise', 'upgrade', '--no-prune')
    assert windows['mise tools'].cleanup[0].argv == ('mise', 'prune', '--tools', '--yes')
    assert [command.argv for command in windows['scoop'].apply] == [('scoop', 'update'), ('scoop', 'update', '--all')]
    assert [command.argv for command in mac['homebrew'].apply] == [
        ('brew', 'upgrade', '--formula'),
        (sys.executable, '-m', 'update.casks'),
    ]
    assert all(command.env == (('HOMEBREW_NO_INSTALL_CLEANUP', '1'),) for command in mac['homebrew'].apply)


@pytest.mark.parametrize(
    ('output', 'behind'),
    [
        ('{"version": "2026.12.11 macos-arm64 (2026-12-17)", "latest": "2026.12.14"}', True),
        ('{"version": "2026.12.14 macos-arm64 (2026-12-20)", "latest": "2026.12.14"}', False),
        ('{"version": "2026.12.14 macos-arm64 (2026-12-20)"}', False),
        ('mise 2026.12.14 available', True),
    ],
)
def test_mise_self_check_reads_the_json_latest(tmp_path: Path, output: str, behind: bool) -> None:
    check = build(tmp_path, 'macos')[0].checks[0]
    assert check.command.argv == ('mise', 'version', '--json')
    assert check.pending(CommandResult(0, output)) is behind


def test_agents_runs_through_git_bash_on_windows(tmp_path: Path) -> None:
    agents = build(tmp_path, 'windows')[5]
    bash = str(tmp_path / 'Git' / 'bin' / 'bash.exe')
    assert agents.apply[0].argv == (bash, 'bin/agent-update', '--apply')
    assert agents.apply[0].cwd == tmp_path / 'home' / '.dotfiles-agents'


def test_absent_tools_mark_their_manager_missing(tmp_path: Path) -> None:
    managers = build(tmp_path, 'windows', absent=('scoop', 'cargo-install-update', 'git'))
    missing = {manager.name: manager.missing for manager in managers if manager.missing}
    assert missing == {
        'cargo tools': 'cargo-install-update not on PATH',
        'agents': 'bash not found',
        'scoop': 'scoop not on PATH',
    }


def test_real_table_runs_in_order_and_skips_the_missing(tmp_path: Path) -> None:
    managers = build(tmp_path, 'windows', absent=('rustup',))
    runner = RecordingRunner({'scoop status': CommandResult(0, 'Everything is ok!')})
    run(Options(assume_yes=True), deps(tmp_path, runner, managers=managers, verifications=()))
    applied = runner.calls[runner.calls.index('mise self-update --yes') :]
    bash = str(tmp_path / 'Git' / 'bin' / 'bash.exe')
    assert applied == [
        'mise self-update --yes',
        'mise upgrade --no-prune',
        'cargo install-update --all',
        'uv tool upgrade --all',
        f'{bash} bin/agent-update --apply',
        'scoop update',
        'scoop update --all',
        'mise prune --tools --yes',
        'scoop cleanup --all',
    ]
    assert not any(call.startswith('rustup') for call in runner.calls)
