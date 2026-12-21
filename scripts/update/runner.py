"""Runs commands. The orchestrator only sees the Runner protocol."""

import os
import subprocess
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from update.errors import CommandNotFoundError
from update.model import Command, CommandResult


__all__ = ['Runner', 'SubprocessRunner']


class Runner(Protocol):
    def run(self, command: Command, *, capture: bool) -> CommandResult:
        """Run `command`. With `capture`, return its output and give it no stdin."""
        ...


@dataclass(frozen=True)
class SubprocessRunner:
    """Runs real processes. `which` resolves the executable, so Windows `.cmd`
    shims such as Scoop's work without a shell."""

    which: Callable[[str], str | None]

    def run(self, command: Command, *, capture: bool) -> CommandResult:
        executable = self.which(command.argv[0])
        if executable is None:
            raise CommandNotFoundError(f'{command.argv[0]} is not on PATH')
        argv = (executable, *command.argv[1:])
        env = {**os.environ, **dict(command.env)}
        if not capture:
            done = subprocess.run(argv, cwd=command.cwd, env=env, check=False)
            return CommandResult(done.returncode)
        captured = subprocess.run(
            argv,
            cwd=command.cwd,
            env=env,
            check=False,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding='utf-8',
            errors='replace',
        )
        return CommandResult(captured.returncode, captured.stdout)
