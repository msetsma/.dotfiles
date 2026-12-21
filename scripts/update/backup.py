"""Copies the mise config and lock tree aside before anything is upgraded."""

import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from update.errors import BackupError


__all__ = ['Backup', 'back_up', 'restore_hint']


@dataclass(frozen=True)
class Backup:
    source: Path
    copy: Path


def back_up(source: Path, backups: Path, now: datetime) -> Backup:
    """Copy `source` as it is on disk, uncommitted changes included."""
    if not source.is_dir():
        raise BackupError(f'Nothing to back up: {source} is not a folder.')
    copy = backups / now.strftime('%Y%m%d-%H%M%S') / source.name
    try:
        shutil.copytree(source, copy)
    except FileExistsError as err:
        raise BackupError(f'Backup folder {copy} already exists.') from err
    return Backup(source, copy)


def restore_hint(backup: Backup) -> tuple[str, ...]:
    return (
        f'Backup of the mise config and locks: {backup.copy}',
        f'To restore: copy its contents over {backup.source}, then run `mise install`.',
    )
