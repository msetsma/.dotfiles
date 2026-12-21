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
    """A platform service that must answer after an update."""

    name: str
    platform: str  # "windows", "macos" or "linux"
    argv: tuple[str, ...]


# Autostart and service checks, run on the named platform only. Empty for now.
# The Mac's LaunchAgent and HTTP checks go here, for example:
#   ServiceCheck("phoenix loaded", "macos", ("launchctl", "print", "gui/501/local.phoenix")),
#   ServiceCheck("phoenix answers", "macos", ("curl", "-fsS", "http://127.0.0.1:6006/healthz")),
SERVICE_CHECKS: tuple[ServiceCheck, ...] = ()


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
        Verification(service.name, Command(service.argv))
        for service in services
        if service.platform == machine.platform
    )
    return (doctor, *_shells(machine), *_glance(machine), *wanted)
