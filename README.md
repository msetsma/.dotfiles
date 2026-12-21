<p><img src="docs/icon.png" alt="Dotfiles icon" width="96" /></p>

# Dotfiles

[![License: MIT](https://img.shields.io/github/license/msetsma/.dotfiles)](LICENSE)
![Platforms](https://img.shields.io/badge/platforms-macOS%20%7C%20Linux%20%7C%20Windows%20(WSL2)-blue)
[![Managed with dotter](https://img.shields.io/badge/managed%20with-dotter-orange)](https://github.com/SuperCuber/dotter)
[![Tasks: mise](https://img.shields.io/badge/tasks-mise-orange)](https://mise.jdx.dev/)
![Last commit](https://img.shields.io/github/last-commit/msetsma/.dotfiles)

Unix-first dotfiles for macOS, Linux, and Windows (via WSL2).

> [!WARNING]
> Feel free to take what you want, but review before installing. `mise run setup` installs packages and symlinks configs into your home directory.

---

## Architecture

The core dev environment (zsh, Neovim, CLI tools) targets unix; Windows reaches it through WSL2. Both platforms converge on the same `common/` configs, and only the GUI layer differs.

```mermaid
flowchart LR
    subgraph macOS
        M[Ghostty, AeroSpace]
    end
    subgraph Linux
        L[Ghostty, GNOME]
    end
    subgraph Windows
        W[WezTerm, komorebi] --> WSL[WSL2]
    end
    M --> C["common/<br/>zsh, Neovim, tmux, CLI tools"]
    L --> C
    WSL --> C
```

---

## Principles

1. **Unix-first**: configs are written for unix. Windows uses WSL2 to run them.
2. **Performance-first**: preference for modern, Rust-based tools (eza, bat, ripgrep, fd).
3. **Easy installation**: `dotter` for symlinks, `mise` for setup automation.

---

## Install

Install Git and [mise](https://mise.jdx.dev/installing-mise.html) first. On Windows use standalone mise, put its shims ahead of Scoop on PATH, and install PowerShell 7.3+, Scoop and the MSVC build tools. On macOS install the Xcode command line tools and Homebrew, then `brew install mise`. Linux needs a compiler, curl and Git.

```sh
git clone git@github.com:msetsma/.dotfiles.git ~/.dotfiles
cd ~/.dotfiles
mise trust
mise run bootstrap
mise run preview
mise run setup
mise run doctor
```

Review the repository before trusting it. Dotter picks `.dotter/<hostname>.toml` unless `.dotter/local.toml` exists. Configure the host before previewing. For WSL use the shared Windows checkout and run `mise run wsl-config` first if you want to copy wsl.conf and set the hostname to mitch-wsl. WSL has its own Dotter cache.

Setup installs Dotter, installs platform packages, deploys the links, then installs the newly linked global tools and extras. It may request system permissions and change your login shell on Linux. On Windows run `windows/ssh/trust-links.ps1` as administrator after new links or Scoop updates if you use SSH. Open a fresh terminal afterward.

## Common tasks

Run these from `~/.dotfiles` or use `mise -C ~/.dotfiles run <task>` elsewhere.

| Command | Effect |
|---|---|
| `mise tasks` | List tasks |
| `mise run preview` | Show pending Dotter changes |
| `mise run deploy` | Apply only the configuration links |
| `mise run tools` | Install missing runtime and CLI dependencies |
| `mise run audit` | List selected runtimes, uv tools and platform packages |
| `mise run check` | Check available updates without installing them |
| `mise run update` | Upgrade platform packages, mise tools, stable Rust and uv tools |
| `mise run doctor` | Check tool versions and preview links |

The shell command `update` checks first and asks before applying updates. Manage any remaining Cargo, npm, Bun and pipx globals separately. Use Git directly to review, commit and push selected files.

### What belongs where

- `mise.toml` contains repository tasks and the pinned Dotter release. `common/mise/config.toml` becomes the global configuration. Use its OS filters for host-specific selections. Python and Node also respect project version files.
- `windows/scoop.json` and `Brewfile` list intentional installations. Keep personal applications outside the manifests. Avoid exporting the entire machine or pruning unlisted packages.
- `uv-tools.txt` lists Python applications. On Windows the extras task sets the user variables `UV_CONFIG_FILE` and `UV_PYTHON_SEARCH_PATH` so uv finds mise Python ahead of other installations. Rerun it after adding a Python minor version.
- Existing machines can run `mise trust`, `mise run bootstrap`, `mise run runtimes` and `mise run doctor` before choosing whether to deploy pending changes. The Mac keeps Homebrew Node and uv for services with absolute paths.

---

## Tools

> [!NOTE]
> Common tools are cross-platform. Installation methods differ by OS.

### Common (all platforms)

[Neovim](https://neovim.io/) | [Zsh](https://www.zsh.org/) + [zinit](https://github.com/zdharma-continuum/zinit) | [tmux](https://github.com/tmux/tmux) | [Mise](https://github.com/jdx/mise) | [Dotter](https://github.com/SuperCuber/dotter) | [Starship](https://github.com/starship/starship) | [fzf](https://github.com/junegunn/fzf) | [eza](https://github.com/eza-community/eza) | [bat](https://github.com/sharkdp/bat) | [ripgrep](https://github.com/BurntSushi/ripgrep) | [fd](https://github.com/sharkdp/fd) | [lazygit](https://github.com/jesseduffield/lazygit) | [Bottom](https://github.com/ClementTsang/bottom) | [Ruff](https://github.com/astral-sh/ruff) | [Glance](https://github.com/glanceapp/glance) | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono)

### macOS-only (GUI layer)

[Ghostty](https://ghostty.org/) | [AeroSpace](https://github.com/nikitabobko/AeroSpace)

### Linux-only (GUI layer)

[Ghostty](https://ghostty.org/) | [GNOME](https://www.gnome.org/) | [linux-surface](https://github.com/linux-surface/linux-surface)

### Windows-only (GUI layer)

[WezTerm](https://github.com/wez/wezterm) | [Firefox](https://www.firefox.com/) + [Betterfox](https://github.com/yokoffing/Betterfox) | [komorebi](https://github.com/LGUG2Z/komorebi) | [whkd](https://github.com/LGUG2Z/whkd) | [yasb](https://github.com/amnweb/yasb) | [Scoop](https://scoop.sh/)

---

## Moshi (remote coding from iPhone)

```mermaid
flowchart LR
    A[iPhone] -->|SSH / Tailscale| B[Windows sshd] --> C[nushell] --> D[herdr] --> E[Claude Code]
```

Push notifications come from native `moshi-hook` (experimental on Windows, Herdr only).

Setup: [docs/ssh-mosh-setup-guide.md](docs/ssh-mosh-setup-guide.md)

---

## Platform Detection

Shell configs use `common/zsh/platform.zsh` to detect the runtime environment:

| Variable | Environment |
|---|---|
| `IS_MAC` | macOS (Darwin) |
| `IS_WSL` | WSL2 (Linux with Microsoft kernel) |
| `IS_WSL_INTEROP` | WSL2 with Windows interop enabled |
| `IS_LINUX` | generic Linux |

This drives platform-specific behavior like clipboard (`pbcopy` vs `clip.exe`), URL opening (`open` vs `wslview`), and credential storage (Keychain vs env files).

---

## Gotchas

<details>
<summary><b>Compiler suite</b></summary>

- **macOS**: Clang (via Xcode command line tools)
- **Windows**: MSVC (Visual Studio Build Tools, "Desktop development with C++" workload)
- **WSL2/Linux**: GCC (installed by `mise run setup`: `build-essential`, `gcc gcc-c++`, or `base-devel`)

</details>

<details>
<summary><b>WSL2 line endings</b></summary>

The repo uses `.gitattributes` to enforce LF line endings for shell scripts. This prevents issues when the repo lives on the Windows filesystem and is accessed from WSL2 via `/mnt/c`.

</details>

<details>
<summary><b>WSL2 hostname</b></summary>

Dotter uses hostname-based machine configs (`.dotter/<hostname>.toml`). If your WSL2 hostname matches your Windows hostname, set a distinct one in `/etc/wsl.conf`:

```ini
[network]
hostname = <host>-wsl
```

</details>

---

## License

[MIT](LICENSE)
