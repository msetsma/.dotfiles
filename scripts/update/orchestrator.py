"""The phases, in order, under one lock: check, ask, back up, apply, verify, clean up."""

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from update.backup import back_up, restore_hint
from update.errors import CommandNotFoundError, PhaseFailedError
from update.lock import LockOwner, Probe, hold_lock
from update.model import Check, Machine, Manager, Verification
from update.runner import Runner


__all__ = ['Deps', 'Options', 'run']

log = logging.getLogger('update')

LOCK_NAME = 'update.lock'


class _Status(Enum):
    PENDING = 'updates available'
    CURRENT = 'up to date'
    SKIPPED = 'skipped'
    FAILED = 'CHECK FAILED'


@dataclass(frozen=True)
class Options:
    check_only: bool = False
    assume_yes: bool = False


@dataclass(frozen=True)
class Deps:
    """Everything the orchestrator touches, passed in so tests can replace it."""

    machine: Machine
    managers: tuple[Manager, ...]
    verifications: tuple[Verification, ...]
    runner: Runner
    clock: Callable[[], datetime]
    confirm: Callable[[str], bool]
    probe: Probe
    pid: int


@dataclass(frozen=True)
class _Report:
    name: str
    status: _Status
    detail: str = ''


def _log_output(output: str) -> None:
    for line in output.strip().splitlines():
        log.info('  %s', line.rstrip())


def _run_check(check: Check, runner: Runner) -> tuple[_Status, str]:
    command = check.command
    log.info('$ %s%s', command.text(), f'  ({check.note})' if check.note else '')
    try:
        result = runner.run(command, capture=True)
    except CommandNotFoundError as err:
        return _Status.FAILED, str(err)
    _log_output(result.output)
    if result.code not in command.ok_codes:
        return _Status.FAILED, f'`{command.text()}` exited {result.code}'
    return (_Status.PENDING if check.pending(result) else _Status.CURRENT), ''


def _check_manager(manager: Manager, runner: Runner) -> _Report:
    log.info('\n== %s ==', manager.name)
    if manager.missing:
        log.info('skipped: %s', manager.missing)
        return _Report(manager.name, _Status.SKIPPED, manager.missing)
    outcomes = [_run_check(check, runner) for check in manager.checks]
    for status in (_Status.FAILED, _Status.PENDING):
        details = [detail for found, detail in outcomes if found is status]
        if details:
            return _Report(manager.name, status, '; '.join(filter(None, details)))
    return _Report(manager.name, _Status.CURRENT)


def _check(deps: Deps) -> None:
    """Report what would change. A failed lookup fails the phase: unknown is not current."""
    reports = [_check_manager(manager, deps.runner) for manager in deps.managers]
    log.info('\nSummary')
    for report in reports:
        detail = f'  ({report.detail})' if report.detail else ''
        log.info('  %-14s %s%s', report.name, report.status.value, detail)
    failed = [report.name for report in reports if report.status is _Status.FAILED]
    if failed:
        raise PhaseFailedError('check', failed)


def _present(managers: tuple[Manager, ...], phase: str) -> tuple[Manager, ...]:
    for manager in managers:
        if manager.missing:
            log.info('%s: skipping %s (%s)', phase, manager.name, manager.missing)
    return tuple(manager for manager in managers if not manager.missing)


def _apply(deps: Deps) -> None:
    """Upgrade one manager at a time. The first failure stops the run."""
    for manager in _present(deps.managers, 'apply'):
        log.info('\n== apply: %s ==', manager.name)
        for command in manager.apply:
            log.info('$ %s', command.text())
            code = deps.runner.run(command, capture=False).code
            if code not in command.ok_codes:
                raise PhaseFailedError('apply', [manager.name], f'`{command.text()}` exited {code}')


def _verify(deps: Deps) -> None:
    """Run every verification, then fail with all that did not pass."""
    failed: list[str] = []
    for verification in deps.verifications:
        command = verification.command
        log.info('\n== verify: %s ==\n$ %s', verification.name, command.text())
        result = deps.runner.run(command, capture=True)
        if not verification.passed(result):
            _log_output(result.output)
            if verification.expect:
                log.info('  expected: %s', verification.expect)
            failed = [*failed, verification.name]
    if failed:
        raise PhaseFailedError('verify', failed, 'old versions were kept')


def _cleanup(deps: Deps) -> None:
    for manager in _present(deps.managers, 'cleanup'):
        for command in manager.cleanup:
            log.info('\n== cleanup: %s ==\n$ %s', manager.name, command.text())
            code = deps.runner.run(command, capture=False).code
            if code not in command.ok_codes:
                raise PhaseFailedError('cleanup', [manager.name], f'`{command.text()}` exited {code}')


def _update(deps: Deps) -> None:
    machine = deps.machine
    source = machine.repo / 'common' / 'mise'
    backup = back_up(source, machine.state_dir / 'backups', deps.clock())
    log.info('\n%s', restore_hint(backup)[0])
    try:
        _apply(deps)
        _verify(deps)
        _cleanup(deps)
    finally:
        # Also reached on failure and on Ctrl+C: the backup is never removed.
        for line in restore_hint(backup):
            log.info(line)
        log.info('Review lock changes: git -C %s status --short -- common/mise', machine.repo)


def run(options: Options, deps: Deps) -> None:
    """Hold the lock from the check through the cleanup."""
    purpose = 'check' if options.check_only else 'update'
    owner = LockOwner(deps.pid, deps.clock().timestamp(), purpose)
    with hold_lock(deps.machine.state_dir / LOCK_NAME, owner, deps.probe):
        _check(deps)
        if options.check_only:
            return
        if not (options.assume_yes or deps.confirm('\nApply updates now? [y/N] ')):
            log.info('Declined. Nothing was installed, upgraded or removed.')
            return
        _update(deps)
        log.info('\nUpdate finished.')
