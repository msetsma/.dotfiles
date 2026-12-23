# Linux (native)

GUI layer for a native Linux desktop. Target machine: Surface Pro 7 (`mitch-linux`) running GNOME with the [linux-surface](https://github.com/linux-surface/linux-surface) kernel.

## Fresh machine

```bash
# git + a compiler first (Fedora shown; Ubuntu: sudo apt install git curl build-essential)
sudo dnf install -y git curl gcc

curl -fsSL https://mise.run | sh
export PATH="$HOME/.local/bin:$PATH"

git clone git@github.com:msetsma/.dotfiles.git ~/.dotfiles
cd ~/.dotfiles
mise trust
mise run linux-surface   # optional; reboot after
mise run setup
mise run linux-desktop
```

Log out and back in so zsh (login shell), the hostname, and GNOME workspaces take effect.

## Troubleshooting

- **dnf prints `Status code: 404` for `copr` repos**: the Fedora release is end of life and COPR stopped building for it (or the project was deleted). Remove unused ones with `sudo rm /etc/yum.repos.d/_copr:copr.fedorainfracloud.org:<owner>:<project>.repo`, and upgrade Fedora with `dnf system-upgrade` (at most two releases per jump).
- **T3 Code drops when the machine sits locked**: the lock is harmless, suspend is not. Plugged in, the machine stays awake when idle (`mise run linux-desktop`) and with the lid closed (`linux/systemd/10-lid.conf`). On battery it suspends after 15 idle minutes or when the lid closes. The power button always suspends.
- **zsh starts without mise tools**: `~/.zshenv` must set `ZDOTDIR` and then source `$ZDOTDIR/.zshenv`. `mise run packages` writes both lines, but only when the file does not exist.

## What maps to what

| macOS | Linux | Notes |
|---|---|---|
| `Brewfile` | `install-tools.sh` | dnf / apt / pacman for what mise cannot install (Ghostty, and VS Code from Microsoft's repo); CLI tools come from `common/mise/config.toml` |
| Ghostty | Ghostty | shared `common/ghostty/config`; `ghostty/platform` holds the Linux overrides |
| AeroSpace | GNOME + `gnome/settings.sh` | `alt+1..7` workspace, `alt+shift+1..7` move window, `alt+f` maximize, `super+Return` Ghostty |
| Keychain (`security`) | `~/.config/databricks/.env-<env>` | already handled by `_use_databricks` |
| `pbcopy` / `open` | `wl-copy` / `xdg-open` | already handled by `common/zsh/adapters.zsh` |
| `~/Library/Application Support/bottom` | `~/.config/bottom` | the `bottom` entry in `mise.toml` |

## Not ported (yet)

- **AeroSpace tiling and app-focus binds** (`ctrl+alt+cmd+<key>`): GNOME has no tiling. Hyprland would fit these, but touch and pen on the Surface are much better on GNOME.
- **Ghostty quick terminal**: needs `wlr-layer-shell`, which GNOME does not implement.
- **Glance**: shared config lives in `common/glance/`, with per-OS `extra-pages.yml` in `macos/glance/` and `windows/glance/`; add a `linux/glance/extra-pages.yml` plus a systemd user unit if wanted.
- **LaunchAgents** (`entra` cache refresh): would become a systemd user timer.
- **Firefox Betterfox**: `windows/firefox/user.js` works here too; map it in a `mise.mitch-linux.toml` once the profile dir exists (`~/.mozilla/firefox/<id>.default-release/user.js`).
