"""Domain errors. Every failure the orchestrator reports inherits UpdateError."""

from collections.abc import Sequence


__all__ = ['BackupError', 'CommandNotFoundError', 'LockHeldError', 'PhaseFailedError', 'UpdateError']


class UpdateError(Exception):
    """Base for every error this package raises on purpose."""


class LockHeldError(UpdateError):
    """Another check or update holds the lock."""


class CommandNotFoundError(UpdateError):
    """A command's executable is not on PATH."""


class BackupError(UpdateError):
    """The mise config and lock tree could not be copied."""


class PhaseFailedError(UpdateError):
    """A phase failed. `names` are the managers or checks that failed in it."""

    def __init__(self, phase: str, names: Sequence[str], detail: str = '') -> None:
        self.phase = phase
        self.names = tuple(names)
        suffix = f' ({detail})' if detail else ''
        super().__init__(f'{phase} failed: {", ".join(self.names)}{suffix}')
