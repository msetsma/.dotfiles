import sys
from datetime import UTC, datetime
from pathlib import Path

import pytest

from update.backup import back_up
from update.errors import BackupError, CommandNotFoundError
from update.model import Command
from update.runner import SubprocessRunner


def test_runner_captures_output_exit_code_and_env() -> None:
    script = "import os, sys; print(os.environ['STAND_IN']); sys.exit(5)"
    runner = SubprocessRunner(lambda _name: sys.executable)
    result = runner.run(Command(('python', '-c', script), env=(('STAND_IN', 'recorded'),)), capture=True)
    assert result.code == 5
    assert result.output.strip() == 'recorded'


def test_runner_names_a_missing_executable() -> None:
    runner = SubprocessRunner(lambda _name: None)
    with pytest.raises(CommandNotFoundError, match='scoop is not on PATH'):
        runner.run(Command(('scoop', 'status')), capture=True)


def test_backup_needs_a_source_and_never_overwrites(tmp_path: Path) -> None:
    now = datetime(2026, 12, 21, 9, 30, 0, tzinfo=UTC)
    with pytest.raises(BackupError):
        back_up(tmp_path / 'absent', tmp_path / 'backups', now)
    (tmp_path / 'mise').mkdir()
    back_up(tmp_path / 'mise', tmp_path / 'backups', now)
    with pytest.raises(BackupError, match='already exists'):
        back_up(tmp_path / 'mise', tmp_path / 'backups', now)
