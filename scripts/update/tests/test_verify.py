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


def test_service_table_runs_on_its_platform_only(tmp_path: Path) -> None:
    services = (
        ServiceCheck('phoenix answers', 'macos', ('curl', '-fsS', 'http://127.0.0.1:6006/healthz')),
        ServiceCheck('localsend', 'windows', ('tasklist',)),
    )
    found = verifications_for(machine(tmp_path, 'macos'), services)
    assert [verification.name for verification in found][-1] == 'phoenix answers'
    assert 'localsend' not in [verification.name for verification in found]


def test_service_is_skipped_when_its_job_is_not_on_the_machine(tmp_path: Path) -> None:
    services = (
        ServiceCheck(
            'work job loaded', 'macos', ('launchctl', 'list', 'work'), needs='Library/LaunchAgents/work.plist'
        ),
    )
    target = machine(tmp_path, 'macos')
    assert 'work job loaded' not in [verification.name for verification in verifications_for(target, services)]
    agents = tmp_path / 'home' / 'Library' / 'LaunchAgents'
    agents.mkdir(parents=True)
    (agents / 'work.plist').touch()
    assert 'work job loaded' in [verification.name for verification in verifications_for(target, services)]


def test_mac_table_is_data_for_macos_with_unique_names_and_no_tokens() -> None:
    names_seen = [service.name for service in SERVICE_CHECKS]
    assert len(names_seen) == len(set(names_seen))
    assert {service.platform for service in SERVICE_CHECKS} == {'macos'}
    assert all(service.needs.startswith('Library/LaunchAgents/') for service in SERVICE_CHECKS)
    assert not any('authorization' in ' '.join(service.argv).lower() for service in SERVICE_CHECKS)


def test_mac_table_covers_the_jobs_and_endpoints_checked_by_hand() -> None:
    by_name = {service.name: service for service in SERVICE_CHECKS}
    assert by_name['com.specparser.phoenix loaded'].argv == ('launchctl', 'list', 'com.specparser.phoenix')
    expected = {argv[-1]: service.expect for service in SERVICE_CHECKS if (argv := service.argv)[0] == 'curl'}
    assert expected == {
        'http://127.0.0.1:8101/mcp': '401',
        'http://127.0.0.1:8102/mcp': '401',
        'http://127.0.0.1:8103/mcp': '401',
        'http://[::1]:8181/health': '200',
        'http://127.0.0.1:6006/healthz': '200',
    }


def test_expected_output_carries_into_the_verification(tmp_path: Path) -> None:
    agents = tmp_path / 'home' / 'Library' / 'LaunchAgents'
    agents.mkdir(parents=True)
    (agents / 'local.mcp.notes.plist').touch()
    found = {v.name: v for v in verifications_for(machine(tmp_path, 'macos'))}
    assert found['notes mcp refuses no token'].expect == '401'
    assert found['local.mcp.notes loaded'].expect == ''
    assert 'phoenix health' not in found
