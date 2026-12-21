from pathlib import Path

from update.tests.support import machine
from update.verify import SERVICE_CHECKS, ServiceCheck, verifications_for


def names(root: Path, platform: str, absent: tuple[str, ...] = ()) -> list[str]:
    target = machine(root, platform, lambda name: None if name in absent else f'/bin/{name}')
    return [verification.name for verification in verifications_for(target)]


def test_windows_checks_doctor_pwsh_and_glance_when_installed(tmp_path: Path) -> None:
    assert names(tmp_path, 'windows') == ['doctor', 'pwsh startup']
    (tmp_path / 'home' / '.glance').mkdir(parents=True)
    (tmp_path / 'home' / '.glance' / 'glance.exe').touch()
    assert names(tmp_path, 'windows') == ['doctor', 'pwsh startup', 'glance config']


def test_unix_checks_each_shell_present(tmp_path: Path) -> None:
    assert names(tmp_path, 'macos', absent=('pwsh',)) == ['doctor', 'zsh startup']
    assert names(tmp_path, 'linux', absent=('pwsh', 'zsh')) == ['doctor']


def test_service_table_is_empty_and_filtered_by_platform(tmp_path: Path) -> None:
    assert SERVICE_CHECKS == ()
    services = (
        ServiceCheck('phoenix answers', 'macos', ('curl', '-fsS', 'http://127.0.0.1:6006/healthz')),
        ServiceCheck('localsend', 'windows', ('tasklist',)),
    )
    found = verifications_for(machine(tmp_path, 'macos'), services)
    assert [verification.name for verification in found][-1] == 'phoenix answers'
    assert 'localsend' not in [verification.name for verification in found]
