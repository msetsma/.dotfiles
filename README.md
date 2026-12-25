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

## How it works

The repo holds the real files. [mise](https://mise.jdx.dev) links, copies, or renders them into the home folder, and installs the tools.

```mermaid
flowchart LR
    GH["GitHub, main"]

    subgraph REPO["~/.dotfiles (the real files)"]
        COMMON["common/<br/>shared configs"]
        PLAT["linux/ macos/ windows/<br/>platform configs"]
        MAP["mise.toml<br/>says what goes where"]
        TOOLS["common/mise/<br/>tool list and lock"]
        PKGS["platform package lists"]
    end

    DEPLOY["mise run deploy"]
    LINK["Links<br/>most configs"]
    COPY["Copies<br/>files other tools write to"]
    RENDER["Rendered templates<br/>themed files"]
    CLI["Runtimes and CLI tools"]
    APPS["Apps, fonts and<br/>system packages"]

    GH <-->|"git pull / push"| REPO
    COMMON --> DEPLOY
    PLAT --> DEPLOY
    MAP --> DEPLOY
    DEPLOY --> LINK
    DEPLOY --> COPY
    DEPLOY --> RENDER
    TOOLS -->|"mise run tools"| CLI
    PKGS -->|"mise run packages"| APPS
```

`mise run setup` runs all three: packages, deploy, tools.

Always edit the file in the repo:

- **Links** pick up the edit at once. Open a new shell or restart the app.
- **Copies and templates** need `mise run deploy`, which overwrites any change made to the deployed file.

---

## Ownership rule

Every tool on a machine has exactly one owner:

1. **mise first**: language runtimes and command-line tools.
2. **Platform manager second**: apps, fonts, and whatever mise cannot install.
3. **Manual last**: the managers themselves, and apps that update themselves or have no package.
4. **Stable paths only**: long-lived configs, autostart entries, and background jobs never point at a patch-version folder. Use Scoop `current`, mise's `global` or minor-version links, or mise shims. On Windows prefer the `global` link: a shim starts mise on every launch.

---

## Where things go

These files are the lists. This README does not repeat them.

| To change | Edit |
|---|---|
| A runtime or CLI tool | [`common/mise/config.toml`](common/mise/config.toml), scoped with `os` |
| A macOS app or font | [`Brewfile`](Brewfile) |
| A Windows app or font | [`windows/scoop.json`](windows/scoop.json) |
| A Linux package | [`linux/install-tools.sh`](linux/install-tools.sh) |
| A Python CLI app | `<platform>/uv-tools.txt`, one per line (create it if missing) |
| A config every platform shares | `common/` |
| A config for one platform | `macos/`, `linux/`, or `windows/` |
| Where a config is deployed, or a task | [`mise.toml`](mise.toml) |
| A config for one machine | `mise.<hostname>.toml`, lowercase short hostname |

`scripts/` holds the code behind the tasks, and `archive/` holds retired configs.

---

## Fresh-machine setup

Cloning over SSH needs a key on your GitHub account. Without one, clone `https://github.com/msetsma/.dotfiles.git`.

### macOS

```sh
xcode-select --install
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
eval "$(/opt/homebrew/bin/brew shellenv)"
curl -fsSL https://mise.run | sh
export PATH="$HOME/.local/bin:$PATH"

git clone git@github.com:msetsma/.dotfiles.git ~/.dotfiles
cd ~/.dotfiles
mise trust
mise run preview
mise run setup
```

Open a new terminal, then run `mise run doctor` from the repo.

Secrets come from the Keychain. [`common/zsh/.secrets.zsh`](common/zsh/.secrets.zsh) shows the service and account names it looks up. `GITHUB_TOKEN` comes from `gh auth login`.

### Linux

See [linux/README.md](linux/README.md).

### Windows

Start in Windows PowerShell 5.1.

1. Turn on **Developer Mode** (search for it in Settings), so symlinks work without admin.
2. Install **Git for Windows**, and **Visual Studio Build Tools** with the "Desktop development with C++" workload.
3. Install Scoop and mise:

   ```powershell
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   Invoke-RestMethod -Uri https://get.scoop.sh | Invoke-Expression
   winget install jdx.mise
   ```

4. Put mise shims ahead of Scoop, and set the tokens Glance needs to start:

   ```powershell
   $shims = "$env:LOCALAPPDATA\mise\shims"
   $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
   if ($userPath -notlike "*$shims*") {
       [Environment]::SetEnvironmentVariable('Path', "$shims;$userPath", 'User')
   }
   [Environment]::SetEnvironmentVariable('GITHUB_TOKEN', '<personal-pat>', 'User')
   [Environment]::SetEnvironmentVariable('GITHUB_TOKEN_WORK', '<work-pat>', 'User')
   ```

5. Open a new shell, clone, and run setup. The tasks run in PowerShell 7, so it is installed first:

   ```powershell
   git clone git@github.com:msetsma/.dotfiles.git "$HOME\.dotfiles"
   cd "$HOME\.dotfiles"
   mise trust
   mise install "aqua:PowerShell/PowerShell@latest"
   $env:Path = "$(mise where 'aqua:PowerShell/PowerShell@latest');$env:Path"
   mise run preview
   mise run setup
   ```

6. Open a new shell and run `mise run doctor` from the repo.
7. Finish Glance and Firefox with [windows/README.md](windows/README.md).

---

## Everyday commands

Run from the repo, or from anywhere with `mise -C ~/.dotfiles run <task>`. `mise tasks` lists them all.

| Command | Effect |
|---|---|
| `mise run preview` | Show what a deploy would change |
| `mise run deploy` | Apply the configs |
| `mise run tools` | Install missing runtimes and CLI tools |
| `mise run check` | Report available updates, install nothing |
| `mise run update` | Check, ask once, upgrade everything, verify, clean up |
| `mise run doctor` | Check the tools and the deployed configs |

`update` also works as a shell command on its own. It backs up the mise config and lock first and prints how to restore them. If a step fails, it stops and names the step.

---

## License

[MIT](LICENSE)
