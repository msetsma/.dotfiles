# Windows Changes

## Disable 'Microsoft Hotkeys'

To disable the annoying hotkeys that open Microsoft apps like copilot, teams, linkedin, etc
run this command as admin in a command prompt.

```cmd
REG ADD HKCU\Software\Classes\ms-officeapp\Shell\Open\Command /t REG_SZ /d rundll32
```

## Glance

The `Glance` scheduled task starts Glance at logon and relaunches it within a
minute if it dies. Put `glance.exe` from the [Glance releases](https://github.com/glanceapp/glance/releases)
in `~/.glance/`, then register the task once per machine:

```powershell
pwsh -File windows/glance/register-task.ps1
```

## Firefox

- `firefox/user.js`: [Betterfox](https://github.com/yokoffing/Betterfox) plus personal overrides (see `MY OVERRIDES`). Symlinked into the profile by `mise run deploy`; the profile path is per host, so it is mapped in `mise.<hostname>.toml`. On a new PC, copy `mise.mitch-pc.toml` and change the profile folder.
- `firefox/autoconfig/`: makes Glance (`http://localhost:8280/`) the real new-tab page, so the address bar stays empty and focused. Needs admin to copy into the Firefox install dir:

  ```cmd
  mise run firefox-autoconfig
  ```

  Re-run after a Firefox reinstall, then restart Firefox.
