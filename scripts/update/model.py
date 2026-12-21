"""Records shared by every phase. All are immutable."""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path


__all__ = ['Check', 'Command', 'CommandResult', 'Machine', 'Manager', 'Verification']


@dataclass(frozen=True)
class Command:
    """One external command. `env` is added to the inherited environment."""

    argv: tuple[str, ...]
    cwd: Path | None = None
    env: tuple[tuple[str, str], ...] = ()
    ok_codes: tuple[int, ...] = (0,)

    def text(self) -> str:
        return ' '.join(self.argv)


@dataclass(frozen=True)
class CommandResult:
    """Exit code and, when the output was captured, stdout and stderr together."""

    code: int
    output: str = ''


@dataclass(frozen=True)
class Check:
    """A read-only command and the rule that reads "updates pending" from it."""

    command: Command
    pending: Callable[[CommandResult], bool]
    note: str = ''


@dataclass(frozen=True)
class Manager:
    """One owner of software: how to check it, upgrade it and clean up after it.

    `missing` holds the reason the manager is absent from this machine; an
    absent manager is reported and skipped in every phase.
    """

    name: str
    checks: tuple[Check, ...] = ()
    apply: tuple[Command, ...] = ()
    cleanup: tuple[Command, ...] = ()
    missing: str | None = None


@dataclass(frozen=True)
class Verification:
    """A command that must succeed after applying, before any cleanup.

    When `expect` is set, the command's trimmed output must also equal it.
    """

    name: str
    command: Command
    expect: str = ''

    def passed(self, result: CommandResult) -> bool:
        if result.code not in self.command.ok_codes:
            return False
        return not self.expect or result.output.strip() == self.expect


@dataclass(frozen=True)
class Machine:
    """Where things are on this machine. `which` finds an executable on PATH."""

    platform: str  # "windows", "macos" or "linux"
    home: Path
    repo: Path
    agents_repo: Path
    state_dir: Path
    which: Callable[[str], str | None]
