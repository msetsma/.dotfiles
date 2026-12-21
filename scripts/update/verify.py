"""What must still work after applying, before old versions are removed."""

from dataclasses import dataclass

from update.model import Command, Machine, Verification


__all__ = ['SERVICE_CHECKS', 'ServiceCheck', 'verifications_for']

# Loads the profile the way a terminal does and fails on any error in it. The
# profile is dot-sourced by hand because `-Command` does not stop on its errors.
_PWSH_STARTUP = "$ErrorActionPreference = 'Stop'; . $PROFILE.CurrentUserAllHosts; $null = Get-Command update"
_ZSH_STARTUP = 'whence -w update >/dev/null'


@dataclass(frozen=True)
class ServiceCheck:
    """A platform service that must answer after an update.

    `needs` is a file under the home folder that defines the service, such as a
    LaunchAgent plist. A machine without it does not run that service, so the
    check is skipped there. `expect`, when set, is the output the command must print.
    """

    name: str
    platform: str  # "windows", "macos" or "linux"
    argv: tuple[str, ...]
    needs: str = ''
    expect: str = ''


def _plist(label: str) -> str:
    return f'Library/LaunchAgents/{label}.plist'


def _loaded(label: str) -> ServiceCheck:
    """`launchctl list <label>` exits 0 when the job is loaded, running or not.

    Timed jobs sit loaded and idle between runs, so loaded is the bar for all.
    """
    return ServiceCheck(f'{label} loaded', 'macos', ('launchctl', 'list', label), needs=_plist(label))


def _status(name: str, url: str, code: int, label: str) -> ServiceCheck:
    """The HTTP status `url` answers with, unauthenticated. `-g` keeps [::1] literal."""
    argv = ('curl', '-sSg', '-o', '/dev/null', '-w', '%{http_code}', '--max-time', '10', url)
    return ServiceCheck(name, 'macos', argv, needs=_plist(label), expect=str(code))


_UNAUTHORIZED = 401
_OK = 200

# LaunchAgents this repo's tools run on the Mac. Corporate agents (Trend Micro)
# and Zoom's updater are not ours and an update cannot break them.
_MAC_JOBS = (
    'local.mcp.notes',
    'local.mcp.sharepoint-mcp',
    'local.mcp.teams-browser',
    'local.qmd.notes',
    'local.qmd.notes-embed',
    'com.msetsma.personal-agent.watch',
    'com.msetsma.entra-cache-refresh',
    'com.specparser.phoenix',
    'com.email-mcp.fts',
)

# Each MCP server must refuse a request without its bearer token. No token is
# sent or stored here: 401 proves the server is up and still checks auth.
_MAC_ENDPOINTS = (
    _status(
        'teams-browser mcp refuses no token', 'http://127.0.0.1:8101/mcp', _UNAUTHORIZED, 'local.mcp.teams-browser'
    ),
    _status('sharepoint mcp refuses no token', 'http://127.0.0.1:8102/mcp', _UNAUTHORIZED, 'local.mcp.sharepoint-mcp'),
    _status('notes mcp refuses no token', 'http://127.0.0.1:8103/mcp', _UNAUTHORIZED, 'local.mcp.notes'),
    # qmd listens on [::1] only; 127.0.0.1 is refused.
    _status('qmd health', 'http://[::1]:8181/health', _OK, 'local.qmd.notes'),
    _status('phoenix health', 'http://127.0.0.1:6006/healthz', _OK, 'com.specparser.phoenix'),
)

# Autostart and service checks, run on the named platform only.
SERVICE_CHECKS: tuple[ServiceCheck, ...] = (*(_loaded(label) for label in _MAC_JOBS), *_MAC_ENDPOINTS)


def _shells(machine: Machine) -> tuple[Verification, ...]:
    found: tuple[Verification, ...] = ()
    if machine.which('pwsh'):
        argv = ('pwsh', '-NoLogo', '-NoProfile', '-Command', _PWSH_STARTUP)
        found = (*found, Verification('pwsh startup', Command(argv)))
    if machine.platform != 'windows' and machine.which('zsh'):
        found = (*found, Verification('zsh startup', Command(('zsh', '-lic', _ZSH_STARTUP))))
    return found


def _glance(machine: Machine) -> tuple[Verification, ...]:
    folder = machine.home / '.glance'
    binary = folder / 'glance.exe'
    if machine.platform != 'windows' or not binary.is_file():
        return ()
    argv = (str(binary), '--config', str(folder / 'glance.yml'), 'config:validate')
    return (Verification('glance config', Command(argv)),)


def verifications_for(
    machine: Machine, services: tuple[ServiceCheck, ...] = SERVICE_CHECKS
) -> tuple[Verification, ...]:
    doctor = Verification('doctor', Command(('mise', 'run', 'doctor'), cwd=machine.repo))
    wanted = tuple(
        Verification(service.name, Command(service.argv), service.expect)
        for service in services
        if service.platform == machine.platform and (not service.needs or (machine.home / service.needs).is_file())
    )
    return (doctor, *_shells(machine), *_glance(machine), *wanted)
