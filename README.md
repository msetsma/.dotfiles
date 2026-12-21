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

## Ownership Rule

Every tool on a machine has exactly one owner:

1. **mise first** (`common/mise/config.toml` + `common/mise/mise.lock` + `common/mise/locks/`): all language runtimes, login shells it can install (PowerShell 7 on Windows), prompt tools, and CLI utilities. CLIs track `latest`; Python, Node, and Go pin release lines.
2. **Platform manager second** (`windows/scoop.json`, `Brewfile`, `linux/install-tools.sh`): GUI apps, fonts, and OS-specific tools mise cannot install (such as `azure-cli` and `jq` on macOS, or WezTerm, komorebi, whkd, yasb, VS Code, and Obsidian on Windows).
3. **Manual last**: the managers themselves (`mise` standalone, Scoop, Homebrew, `rustup`) and apps that self-update or have no manager package (listed under [Manual installs](#manual-installs)).
4. **Stable paths only**: long-lived configs, autostart entries, and background jobs reference only stable paths (mise shims, Scoop `current`, or mise's Python minor-version links such as `installs/python/3.14`), never patch-version folders.

---

## Architecture

Each platform runs its native shell: PowerShell 7 on Windows, zsh on macOS and Linux. mise deploys every config via the `[dotfiles]` table in `mise.toml` (links, copies, and Tera templates from `common/` and the platform folders).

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
| `common/` | Shared configs: mise (`config.toml`, `mise.lock`, `locks/`), Starship, uv, Cargo, Ruff, fastfetch, global Git ignore, Glance, Catppuccin theme, plus zsh, Ghostty, and bottom (macOS/Linux). |
| `windows/` | PowerShell 7 profile and `conf.d/`, WezTerm, komorebi, whkd, yasb, Glance pages and scheduled task, Firefox (`user.js`), startup script, `scoop.json`, and `wsl/.wslconfig` (for Docker Desktop). |
| `macos/` | AeroSpace, Ghostty overrides, Glance pages, `uv-tools.txt`, and LaunchAgents. |
| `linux/` | Ghostty overrides, GNOME settings, Surface kernel installer, and `install-tools.sh`. |
| `scripts/` | Platform scripts (`platform.ps1`, `platform.sh`) and the cross-platform `update` orchestrator (`scripts/update/`). |
| `mise.toml` | Repo tasks and `[dotfiles]` entries, each scoped by OS via `variants`. |
| `mise.<hostname>.toml` | Host-specific `[dotfiles]` entries (lowercase short hostname), such as the Firefox profile path on `mitch-pc`. |
| `Brewfile` | macOS Homebrew formulae, casks, taps, and fonts. |
| `archive/` | Retired configs kept for reference. |

---

## Fresh-Machine Setup

### Windows (from Windows PowerShell 5.1)

Run these prerequisites before cloning so mise can install PowerShell 7 and create real symlinks:

1. **Enable Developer Mode** (required for unprivileged symlinks): Settings -> System -> For developers -> Developer Mode.
2. **Install Git for Windows** (standalone installer, default options) and **Visual Studio 2022 Build Tools** with the "Desktop development with C++" workload (required for Cargo/MSVC builds).
3. **Install Scoop and standalone mise** from Windows PowerShell 5.1:

   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression
   winget install jdx.mise
   ```

4. **Set user environment variables and PATH** (put mise shims ahead of Scoop):

   ```powershell
   [Environment]::SetEnvironmentVariable('XDG_CONFIG_HOME', "$HOME\.config", 'User')
   # Required by Glance GitHub widgets (personal + SSO-authorized work token):
   [Environment]::SetEnvironmentVariable('GITHUB_TOKEN', '<personal-pat>', 'User')
   [Environment]::SetEnvironmentVariable('GITHUB_TOKEN_WORK', '<work-pat>', 'User')

   $shims = "$env:LOCALAPPDATA\mise\shims"
   $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
   if ($userPath -notlike "*$shims*") {
       [Environment]::SetEnvironmentVariable('Path', "$shims;$userPath", 'User')
   }
   ```

5. **Open a fresh shell, clone, and run setup** (mise installs PowerShell 7 and all CLI tools; Scoop installs GUI apps and fonts):

   ```powershell
   git clone git@github.com:msetsma/.dotfiles.git "$HOME\.dotfiles"
   cd "$HOME\.dotfiles"
   mise trust
   mise run preview
   mise run setup
   mise run doctor
   ```

6. **Host-specific Firefox profile:** Firefox generates a random profile folder name per install. On a new Windows PC, create or update `mise.<hostname>.toml` with your profile path (see `mise.mitch-pc.toml`).
7. **Glance scheduled task:** register Glance to start at login via `windows/glance/register-task.ps1` after installing `glance.exe` into `~/.glance/`.

### macOS

1. **Install prerequisites:**

   ```sh
   xcode-select --install
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   curl https://mise.run | sh   # installs standalone ~/.local/bin/mise
   ```

2. **Clone and run setup:**

   ```sh
   git clone git@github.com:msetsma/.dotfiles.git ~/.dotfiles
   cd ~/.dotfiles
   ~/.local/bin/mise trust
   ~/.local/bin/mise run preview
   ~/.local/bin/mise run setup
   ~/.local/bin/mise run doctor
   ```

3. **Keychain items read by `common/zsh/.secrets.zsh`:** add these generic password entries in macOS Keychain if you use Azure OpenAI:

   | Env var | Keychain service (`-s`) | Keychain account (`-a`) |
   |---|---|---|
   | `AZURE_OPENAI_BASE_URL` | `azure-openai-endpoint` | `azure-openai` |
   | `AZURE_RESOURCE_NAME` | `resource_name` | (none) |
   | `AZURE_OPENAI_API_KEY` | `azure-openai-api-key` | `azure-openai` |

   `GITHUB_TOKEN` is derived automatically at shell startup from `gh auth token` after `gh auth login`.

4. **Notes:** `Brewfile` declares the required taps (`nikitabobko/tap`, `mattt/tap`). Raycast is kept installed locally outside this repo. Glance configs link to `~/.glance/` on macOS as well; ignore or remove those entries if you do not run Glance on Mac.

### Linux

Install a C compiler, `curl`, `git`, and standalone mise (`curl https://mise.run | sh`), then run:

```sh
git clone git@github.com:msetsma/.dotfiles.git ~/.dotfiles
cd ~/.dotfiles
mise trust
mise run preview
mise run setup
mise run doctor
```

On `mitch-linux`, `scripts/platform.sh` also selects the `linux-desktop` mise environment so the Ghostty entries apply.

---

## Common Tasks

Run from `~/.dotfiles` or pass `mise -C ~/.dotfiles run <task>` from anywhere.

| Command | Effect |
|---|---|
| `mise tasks` | List all tasks |
| `mise run preview` | Show pending dotfile changes, or print `Nothing pending` |
| `mise run deploy` | Apply `[dotfiles]` entries (links, copies, rendered templates) |
| `mise run tools` | Install missing runtimes and CLI tools |
| `mise run audit` | List active runtimes, uv tools, and platform packages |
| `mise run check` | Check for available updates without installing anything |
| `mise run update` | Check, ask once, back up mise locks, upgrade every manager, verify, then clean up |
| `mise run doctor` | Verify tool versions and dotfile status |

### How `update` works

The shell command `update` calls `mise run update` (`scripts/update/`):

- Acquires a single lock across check, apply, verify, and cleanup (stale locks from dead processes are cleared).
- Checks every manager without modifying disk, then prompts once (`update --check` only reports; `update --yes` skips the prompt).
- Backs up `common/mise/config.toml` and locks to `%LOCALAPPDATA%\dotfiles-update` (Windows) or `~/.local/state/dotfiles-update` (macOS/Linux) before applying.
- Applies in order: `mise self-update`, `mise upgrade`, Rust (`rustup`), Cargo tools, uv tools, `~/.dotfiles-agents`, and Scoop / Homebrew / Linux packages. Running macOS casks and root-owned app bundles are skipped with a clear message instead of being killed.
- Verifies doctor, shell startup, Glance config (Windows), and background LaunchAgents/endpoints (macOS) before running cleanup. Exits nonzero and names the manager on any failure.

### What belongs where

- `mise.toml`: repo tasks and `[dotfiles]` mappings. Only entries with `mode = "template"` are rendered (Tera); themed files load `common/theme/catppuccin-mocha.toml` on line 1. `~/.config/mise` is a single folder link to `common/mise`, so lock updates land directly in the repo.
- `windows/scoop.json` and `Brewfile`: intentional platform-specific apps and fonts only.
- `<platform>/uv-tools.txt`: Python CLI apps per platform. On Windows, `mise run extras` sets `UV_CONFIG_FILE` and `UV_PYTHON_SEARCH_PATH` (minor-version links only, never shims) so uv keeps using mise's Python across patch upgrades.

---

## Manual Installs

Tools not owned by mise, Scoop, or Homebrew (updated by hand or via their built-in updaters):

| Tool | Windows | macOS |
|---|---|---|
| `mise` | Standalone (`mise self-update`) | Standalone in `~/.local/bin` (`mise self-update`) |
| `scoop` / `Homebrew` | Scoop (`scoop update`) | Homebrew (`brew update`) |
| `rustup` | Standalone (driven by mise) | Standalone (driven by mise) |
| Git | Git for Windows installer | Apple Git (Xcode CLT) |
| Build toolchain | Visual Studio 2022 Build Tools (C++) | Xcode Command Line Tools |
| Docker Desktop | Installer | Installer |
| Glance | Binary in `~/.glance/` + scheduled task | (optional) |
| Raycast | | Standalone (kept outside dotfiles) |
| Claude Code, Codex, Antigravity | Self-updating | Self-updating |

---

## Gotchas

<details>
<summary><b>Line endings</b></summary>

`.gitattributes` enforces LF for shell scripts (`*.sh`, `*.zsh`) and Lua (`*.lua`), and CRLF for PowerShell (`*.ps1`). Copies and templates preserve the working tree's line endings.

</details>

<details>
<summary><b>PowerShell 7 profile</b></summary>

`windows/powershell/profile.ps1` deploys as a copy to `~/Documents/PowerShell/profile.ps1` and dot-sources `~/.config/powershell/conf.d/*.ps1`. It returns early under `-NonInteractive` so agents and scripts keep stock commands. Tool init is cached in `~/.cache/powershell`; run `rld -Regen` after upgrading starship, carapace, or vivid.

</details>

---

## License

[MIT](LICENSE)
