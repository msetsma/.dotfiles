import json
from pathlib import Path

import pytest

from update.errors import LockHeldError, PhaseFailedError
from update.model import Command, CommandResult, Manager, Verification
from update.orchestrator import LOCK_NAME, Options, run
from update.tests.support import NOW, OWN_PID, RecordingRunner, deps, stand_in


CHECKS = ['alpha check', 'beta check', 'gamma check']
APPLIES = ['alpha apply', 'beta apply', 'gamma apply']
CLEANS = ['alpha clean', 'beta clean', 'gamma clean']


def lock_file(root: Path) -> Path:
    return root / 'state' / LOCK_NAME


def backups(root: Path) -> list[Path]:
    return sorted((root / 'state' / 'backups').glob('*/mise'))


def test_full_run_checks_applies_verifies_then_cleans(tmp_path: Path) -> None:
    runner = RecordingRunner()
    run(Options(), deps(tmp_path, runner))
    assert runner.calls == [*CHECKS, *APPLIES, 'doctor', *CLEANS]
    assert not lock_file(tmp_path).exists()


def test_check_only_stops_after_the_summary(tmp_path: Path) -> None:
    runner = RecordingRunner()
    run(Options(check_only=True), deps(tmp_path, runner))
    assert runner.calls == CHECKS
    assert backups(tmp_path) == []
    assert not lock_file(tmp_path).exists()


def test_failed_lookup_fails_the_check_and_never_asks(tmp_path: Path) -> None:
    runner = RecordingRunner({'beta check': CommandResult(1, 'registry unreachable')})
    asked: list[str] = []
    with pytest.raises(PhaseFailedError) as caught:
        run(Options(), deps(tmp_path, runner, confirm=lambda question: bool(asked.append(question))))
    assert caught.value.phase == 'check'
    assert caught.value.names == ('beta',)
    assert runner.calls == CHECKS  # the other managers were still checked
    assert asked == []
    assert not lock_file(tmp_path).exists()


def test_declined_prompt_runs_nothing_after_check(tmp_path: Path) -> None:
    runner = RecordingRunner()
    run(Options(), deps(tmp_path, runner, confirm=lambda _question: False))
    assert runner.calls == CHECKS
    assert backups(tmp_path) == []


def test_yes_skips_the_prompt(tmp_path: Path) -> None:
    def refuse(_question: str) -> bool:
        raise AssertionError('asked despite --yes')

    runner = RecordingRunner()
    run(Options(assume_yes=True), deps(tmp_path, runner, confirm=refuse))
    assert runner.calls[-1] == 'gamma clean'


def test_backup_copies_the_tree_as_it_is_on_disk(tmp_path: Path) -> None:
    run(Options(), deps(tmp_path, RecordingRunner()))
    (copy,) = backups(tmp_path)
    assert copy.parent.name == NOW.strftime('%Y%m%d-%H%M%S')
    assert (copy / 'config.toml').read_text(encoding='utf-8') == '[tools]\n'
    assert (copy / 'locks' / 'a.lock').read_text(encoding='utf-8') == 'uncommitted\n'
    assert tmp_path / 'repo' not in copy.parents


def test_apply_failure_stops_later_managers_and_cleanup(tmp_path: Path) -> None:
    runner = RecordingRunner({'beta apply': CommandResult(7)})
    with pytest.raises(PhaseFailedError) as caught:
        run(Options(), deps(tmp_path, runner))
    assert caught.value.phase == 'apply'
    assert caught.value.names == ('beta',)
    assert 'exited 7' in str(caught.value)
    assert runner.calls == [*CHECKS, 'alpha apply', 'beta apply']
    assert len(backups(tmp_path)) == 1
    assert not lock_file(tmp_path).exists()


def test_failed_verification_skips_cleanup(tmp_path: Path) -> None:
    runner = RecordingRunner({'doctor': CommandResult(1, 'python missing')})
    with pytest.raises(PhaseFailedError) as caught:
        run(Options(), deps(tmp_path, runner))
    assert caught.value.phase == 'verify'
    assert caught.value.names == ('doctor',)
    assert runner.calls == [*CHECKS, *APPLIES, 'doctor']


def test_verification_with_wrong_output_fails(tmp_path: Path) -> None:
    probe = Verification('mcp refuses no token', Command(('probe',)), expect='401')
    runner = RecordingRunner({'probe': CommandResult(0, '200')})
    with pytest.raises(PhaseFailedError) as caught:
        run(Options(), deps(tmp_path, runner, verifications=(probe,)))
    assert caught.value.names == ('mcp refuses no token',)
    assert runner.calls == [*CHECKS, *APPLIES, 'probe']


def test_verification_with_expected_output_passes(tmp_path: Path) -> None:
    probe = Verification('mcp refuses no token', Command(('probe',)), expect='401')
    runner = RecordingRunner({'probe': CommandResult(0, '401\n')})
    run(Options(), deps(tmp_path, runner, verifications=(probe,)))
    assert runner.calls == [*CHECKS, *APPLIES, 'probe', *CLEANS]


def test_interrupted_run_releases_the_lock_and_keeps_the_backup(tmp_path: Path) -> None:
    runner = RecordingRunner({'beta apply': KeyboardInterrupt()})
    with pytest.raises(KeyboardInterrupt):
        run(Options(), deps(tmp_path, runner))
    assert runner.calls == [*CHECKS, 'alpha apply', 'beta apply']
    assert not lock_file(tmp_path).exists()
    assert len(backups(tmp_path)) == 1


def test_missing_manager_is_skipped_in_every_phase(tmp_path: Path) -> None:
    managers = (stand_in('alpha'), Manager(name='beta', missing='beta not on PATH'), stand_in('gamma'))
    runner = RecordingRunner()
    run(Options(), deps(tmp_path, runner, managers=managers))
    assert runner.calls == [
        'alpha check',
        'gamma check',
        'alpha apply',
        'gamma apply',
        'doctor',
        'alpha clean',
        'gamma clean',
    ]


def test_second_check_is_refused_while_one_runs(tmp_path: Path) -> None:
    """The first check is still inside its lookup when a second one starts."""
    second = RecordingRunner()
    attempts: list[Exception] = []

    class Competing(RecordingRunner):
        def run(self, command: Command, *, capture: bool) -> CommandResult:
            if not attempts:
                try:
                    run(Options(check_only=True), deps(tmp_path, second, pid=OWN_PID + 1))
                except LockHeldError as err:
                    attempts.append(err)
            return super().run(command, capture=capture)

    first = Competing()
    run(Options(check_only=True), deps(tmp_path, first))
    assert first.calls == CHECKS
    assert second.calls == []
    assert 'Another check is running' in str(attempts[0])
    assert not lock_file(tmp_path).exists()


def test_stale_lock_from_a_dead_process_is_cleared(tmp_path: Path) -> None:
    lock_file(tmp_path).parent.mkdir(parents=True)
    lock_file(tmp_path).write_text(json.dumps({'pid': 999, 'started': 1.0, 'purpose': 'update'}), encoding='utf-8')
    probed: list[int] = []
    runner = RecordingRunner()
    run(Options(check_only=True), deps(tmp_path, runner, probe=lambda pid, _started: bool(probed.append(pid))))
    assert probed == [999]
    assert runner.calls == CHECKS
    assert not lock_file(tmp_path).exists()


def test_live_lock_is_left_alone(tmp_path: Path) -> None:
    lock_file(tmp_path).parent.mkdir(parents=True)
    content = json.dumps({'pid': 999, 'started': 1.0, 'purpose': 'update'})
    lock_file(tmp_path).write_text(content, encoding='utf-8')
    runner = RecordingRunner()
    with pytest.raises(LockHeldError, match='pid 999'):
        run(Options(), deps(tmp_path, runner))
    assert runner.calls == []
    assert lock_file(tmp_path).read_text(encoding='utf-8') == content
