<p><img src="docs/icon.png" alt="Dotfiles icon" width="96" /></p>

# Dotfiles

[![License: MIT](https://img.shields.io/github/license/msetsma/.dotfiles)](LICENSE)
![Platforms](https://img.shields.io/badge/platforms-macOS%20%7C%20Linux%20%7C%20Windows-blue)
[![Managed with mise](https://img.shields.io/badge/managed%20with-mise-orange)](https://mise.jdx.dev/dotfiles.html)
![Last commit](https://img.shields.io/github/last-commit/msetsma/.dotfiles)

Dotfiles for macOS, Linux, and native Windows.

> [!WARNING]
> Feel free to take what you want, but review before installing. `mise run setup` installs packages and symlinks configs into your home directory.

---

## Architecture

Each platform runs its native shell: PowerShell 7 on Windows, zsh on macOS and Linux. Tools come from mise first; Scoop, Homebrew or the Linux distro packages install what mise does not. mise also deploys the configs: the `[dotfiles]` table in `mise.toml` links, copies or renders files from `common/` and the platform folders into the home directory.

```mermaid
flowchart LR
    T["Tools: mise first,<br/>then Scoop, Homebrew<br/>or distro packages"]
    C["common/ and<br/>platform configs"] --> D["mise dotfiles<br/>per-OS and per-host deploy"]
    subgraph Windows
        W["PowerShell 7, WezTerm<br/>komorebi, whkd, yasb, Glance"]
    end
    subgraph macOS
        M["zsh, Ghostty<br/>AeroSpace, Glance"]
    end
    subgraph Linux
        L["zsh, Ghostty, GNOME"]
    end
    T --> W
    T --> M
    T --> L
    D --> W
    D --> M
    D --> L
```

## Layout

| Path | Contents |
|---|---|
| `common/` | Configs shared across platforms: mise, Starship, uv, Cargo, Ruff, fastfetch, the global Git ignore, Glance and the Catppuccin theme. Also zsh, the bash helpers, Ghostty and bottom, which only macOS and Linux use. |
| `windows/` | PowerShell 7 profile, WezTerm, komorebi, whkd, yasb, Glance pages and scheduled task, Firefox, the startup script, `scoop.json`, and `wsl/.wslconfig` (kept for Docker Desktop). |
| `macos/` | AeroSpace, Ghostty overrides, Glance pages and LaunchAgents. |
| `linux/` | Ghostty overrides, GNOME settings, the Surface kernel installer and `install-tools.sh`. |
| `scripts/` | The platform scripts behind the mise tasks. |
| `mise.toml` | Repository tasks and the `[dotfiles]` entries, each scoped to its OS with `variants`. |
| `mise.<hostname>.toml` | Entries for one host only, such as the Firefox profile on `mitch-pc`. |
| `Brewfile` | Homebrew packages for macOS. |
| `archive/` | Retired configs kept for reference. |

---

## Principles

1. **Native shells**: zsh on macOS and Linux, PowerShell 7 on Windows.
2. **Performance-first**: preference for modern, Rust-based tools (eza, bat, ripgrep, fd).
3. **mise first**: mise is the first choice for tools. Scoop, Homebrew or distro packages cover what it cannot install.
4. **Easy installation**: mise deploys the configs and its tasks automate setup.

---

## Install

Install Git and [mise](https://mise.jdx.dev/installing-mise.html) first. On Windows use standalone mise, put its shims ahead of Scoop on PATH, and install PowerShell 7.3+, Scoop and the MSVC build tools. On macOS install the Xcode command line tools, Homebrew and standalone mise (`curl https://mise.run | sh`, which installs `~/.local/bin/mise`). Linux needs a compiler, curl and Git.

```sh
git clone git@github.com:msetsma/.dotfiles.git ~/.dotfiles
cd ~/.dotfiles
mise trust
mise run preview
mise run setup
mise run doctor
```

Review the repository before trusting it. The `preview` and `deploy` tasks run `mise -E <hostname> dotfiles ...`, so entries in `mise.<hostname>.toml` (lowercase short hostname) apply on that host only. `mitch-linux` also selects the `linux-desktop` environment, which the Ghostty entries wait for (`scripts/platform.sh`). Windows needs Developer Mode on, because the links are real symlinks.

Setup installs platform packages, deploys the links, then installs the newly linked global tools and extras. It may request system permissions and change your login shell on Linux. Open a fresh terminal afterward.

## Common tasks

Run these from `~/.dotfiles` or use `mise -C ~/.dotfiles run <task>` elsewhere.

| Command | Effect |
|---|---|
| `mise tasks` | List tasks |
| `mise run preview` | Show pending dotfile changes, or say that nothing is pending |
| `mise run deploy` | Apply the `[dotfiles]` entries: links, copies and rendered templates |
| `mise run tools` | Install missing runtime and CLI dependencies |
| `mise run audit` | List selected runtimes, uv tools and platform packages |
| `mise run check` | Check available updates without installing them |
| `mise run update` | Check, ask once, back up the mise locks, upgrade every manager, verify, then clean up |
| `mise run doctor` | Check tool versions and preview links |

The shell command `update` runs `mise run update`: one check, one question, then mise itself, mise tools, Rust, Cargo tools, uv tools, the agents repo and Scoop, Homebrew or the Linux package manager, under one lock. It stops at the first failure and names the manager. `update --check` only reports, `update --yes` skips the question. The mise config and locks are copied to the state folder (`%LOCALAPPDATA%\dotfiles-update` or `~/.local/state/dotfiles-update`) before anything is applied. Manage any remaining npm, Bun and pipx globals separately. Use Git directly to review, commit and push selected files.

### What belongs where

- `mise.toml` contains repository tasks and the `[dotfiles]` entries. Only entries with `mode = "template"` are rendered (Tera); the themed files load `common/theme/catppuccin-mocha.toml` on their first line. `~/.config/mise` is one folder link to `common/mise`, so `common/mise/config.toml` becomes the global configuration and new lock folders land in the repo. Use its OS filters for host-specific selections. Python and Node also respect project version files.
- `windows/scoop.json` and `Brewfile` list intentional installations. Keep personal applications outside the manifests. Avoid exporting the entire machine or pruning unlisted packages.
- `<platform>/uv-tools.txt` (`macos/`, `linux/` or `windows/`) lists the Python applications for that platform, one per line. A platform without the file installs none. On Windows the extras task sets the user variables `UV_CONFIG_FILE` and `UV_PYTHON_SEARCH_PATH` so uv finds mise Python ahead of other installations. Rerun it after adding a Python minor version.
- Existing machines can run `mise trust`, `mise run runtimes` and `mise run doctor` before choosing whether to deploy pending changes.

---

## Tools

> [!NOTE]
> Common tools are cross-platform. Installation methods differ by OS.

### Common (all platforms)

[Mise](https://github.com/jdx/mise) | [Starship](https://github.com/starship/starship) | [fzf](https://github.com/junegunn/fzf) | [eza](https://github.com/eza-community/eza) | [bat](https://github.com/sharkdp/bat) | [ripgrep](https://github.com/BurntSushi/ripgrep) | [fd](https://github.com/sharkdp/fd) | [lazygit](https://github.com/jesseduffield/lazygit) | [Ruff](https://github.com/astral-sh/ruff) | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)

### macOS and Linux

[Zsh](https://www.zsh.org/) + [zinit](https://github.com/zdharma-continuum/zinit) | [Ghostty](https://ghostty.org/) | [Bottom](https://github.com/ClementTsang/bottom)

### macOS-only

[AeroSpace](https://github.com/nikitabobko/AeroSpace) | [Glance](https://github.com/glanceapp/glance)

### Linux-only

[GNOME](https://www.gnome.org/) | [linux-surface](https://github.com/linux-surface/linux-surface)

### Windows-only

[PowerShell 7](https://github.com/PowerShell/PowerShell) | [WezTerm](https://github.com/wez/wezterm) | [komorebi](https://github.com/LGUG2Z/komorebi) | [whkd](https://github.com/LGUG2Z/whkd) | [yasb](https://github.com/amnweb/yasb) | [Glance](https://github.com/glanceapp/glance) | [Firefox](https://www.firefox.com/) + [Betterfox](https://github.com/yokoffing/Betterfox) | [Scoop](https://scoop.sh/)

---

## Platform Detection

On macOS and Linux the zsh config uses `common/zsh/platform.zsh` to detect the platform:

| Variable | Environment |
|---|---|
| `IS_MAC` | macOS (Darwin) |
| `IS_LINUX` | Linux |

This drives platform-specific behavior like clipboard (`pbcopy` vs `wl-copy`), URL opening (`open` vs `xdg-open`), and credential storage (Keychain vs env files).

---

## Gotchas

<details>
<summary><b>Compiler suite</b></summary>

- **macOS**: Clang (via Xcode command line tools)
- **Windows**: MSVC (Visual Studio Build Tools, "Desktop development with C++" workload)
- **Linux**: GCC (installed by `mise run setup`: `build-essential`, `gcc gcc-c++`, or `base-devel`)

</details>

<details>
<summary><b>Line endings</b></summary>

The repo uses `.gitattributes` to enforce LF line endings for shell scripts, so a checkout made on Windows still runs under Git Bash, macOS and Linux.

</details>

---

## License

[MIT](LICENSE)
