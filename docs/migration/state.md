# Verified state on 21 December 2026

A snapshot. Refresh it before acting on it. Part of the [migration plan](../migration-plan.md).

Each machine was checked by the author's audits and then by an independent reviewer on that machine. Corrections from those reviews are folded in. Nothing here has been refreshed since 21 December 2026.

## Both machines

- Both machines had `~/.dotfiles` clean at `083bbf7` when audited. The plan documents and the base Git ignore were committed after that.
- mise 2026.12.11 on both. 2026.12.14 is available.
- `bash scripts/test-migration.sh` passes. `mise run check` passes, and it refreshes Scoop or Homebrew metadata when it runs.
- Locked versions: bun 1.5.0, beads 1.4.0, go 1.26.12, herdr 0.9.5, node 26.15.1, corepack 0.37.0, python 3.14.11, ruff 0.17.8, uv 0.14.0, rust stable. Dotter 0.13.4 is pinned in the root `mise.toml` and is not in the lock. Mac only: terraform 1.17.3. Mac and Linux: lua 5.1. Windows only: Bitwarden CLI 2026.11.2, claude-agent-acp 0.118.1, qmd 2.9.0.
- New release lines exist for Python (3.15) and Go (1.27). Dotter 0.13.5 exists.

## Windows

- Live pieces of the retired setup: `sshd` runs automatically with two firewall rules, `HKLM\SOFTWARE\OpenSSH\DefaultShell` points at Scoop Nushell, a `MoshiHook` Run entry starts at logon, and Herdr has a standalone release, a `Programs\Herdr` junction, `herdr-app`, `herdr-core` and session data.
- WSL has two distros, `Ubuntu` and `docker-desktop`. Docker Desktop is installed.
- Shell launchers: mise tasks and `scripts/platform.ps1` need `pwsh`. WezTerm launches bare `nu.exe`. Windows Terminal defaults to Windows PowerShell and has an Ubuntu profile. T3 Code tries `pwsh.exe`, then Windows PowerShell. No scheduled task calls `pwsh` or Nushell directly.
- `bash` resolves to Git Bash first in one shell and to the WSL launcher in `System32` first in another, so it depends on the context.
- LocalSend's executable is `localsend_app.exe`. Scoop keeps its settings in a persist folder.
- `btm`, `coreutils` and `sccache` already resolve through the mise shims folder because mise's Rust points at `.cargo\bin`. Cargo still owns them.
- Git remotes: both dotfiles repos and the vendor repos use SSH. The five Scoop bucket remotes use HTTPS.

- The lockfile is not deployed. `mise run preview` shows nine pending links (`common/mise/mise.lock` plus eight files under `common/mise/locks`) and the Git ignore copy, and exits 1 because `~/.config/git/ignore` already exists. That file holds one Claude rule repeated 63 times. `~/.config/mise/config.toml` is a symlink into the repo.
- Go 1.26.12 is installed. It was missing in the morning and was installed as a side effect of a prototype run on 21 December (a `mise x` call outside this repo, where auto-install is on). `mise ls --missing` is now empty.
- Extra mise versions installed: go 1.27.5, python 3.15.0, 3.13.18, 3.12.16, node 26.12.0, herdr 0.9.3.
- Project pins found in `~/dev` and `~/source` to depth 3: DuckStack and duckyPad-Configurator pin Python 3.13. au05-companion pins Node 26.12.0 and Rust 1.100.1 (`rust-toolchain.toml`). The highest Python floor is `>=3.14`. No project at that depth has a `go.mod`. A nested test fixture under `~/dev/t3code/.repos/alchemy` asks for Go 1.27.1.
- uv: user variables `UV_CONFIG_FILE` and `UV_PYTHON_SEARCH_PATH` are set. The search path still lists the 3.15 and 3.12 folders. uv-managed Pythons 3.14.8, 3.13.16 and 3.12.15 exist. One uv tool: `entra-mcp`.
- Scoop reports 24 updates, including Nushell 0.116.1 to 0.118.0 and ripgrep 15.2 to 16.0.
- Scoop apps not in `windows/scoop.json`: d2, graphviz, firacode, tinynvidiaupdatechecker.
- Cargo installs: bottom, cargo-update, coreutils, sccache, zoetrope. rustup has extra toolchains 1.92.0 and 1.100.1.
- Duplicates: Obsidian standalone 1.12.7 beside Scoop 1.15.1. JetBrainsMono installer 3.3.0 beside Scoop 3.5.1. `wget` beside `wget2` (different executables). Herdr standalone 0.9.4 and 0.9.5 in `~/.herdr`, plus `herdr-app` and `herdr-core`, beside mise Herdr.
- `%APPDATA%\npm` holds npm, npx, vsce and neovim-node-host wrappers. Only the last is clearly Neovim's.
- Chocolatey remains and owns the VS 2019 Build Tools packages. No manager owns Git for Windows 2.47.1, PowerShell 7.6, rustup or Visual Studio 2022. Glance runs from `~/.glance/glance.exe` through the `\Glance` scheduled task, with no recorded install or update owner.
- Saved paths that outlive versions: the LocalSend autostart Run key points at `scoop\apps\localsend\1.17.0`. The Starship init caches for PowerShell (`~/.cache/powershell/starship.ps1`) and Nushell (`%APPDATA%\nushell\vendor\autoload\starship.nu`) hold the absolute Scoop Starship path. `windows/ssh/setup-sshd.ps1:6` and `windows/herdr/config.toml:25` hold the Scoop Nushell path.
- The T3 Code agent session PATH has a standalone Herdr folder and old Volta, Node and pnpm folders beside the mise shims. Not yet traced.

## Mac

- Zero pending Dotter changes. `mise.lock` and the lock files are linked. Doctor passes in a fresh login shell.
- mise comes from Homebrew (`/opt/homebrew/bin/mise`). All 57 shims in `~/.local/share/mise/shims` are links to that path.
- `~/.config/uv/uv.toml` sets `python-preference = "system"`, so uv picks mise version folders and Homebrew Pythons before its own managed ones.
- Herdr's server is running (since 13 November) with five shells inside it. The owner confirmed they are stale.
- `~/.gitconfig` sets `core.excludesfile` to `~/.gitignore_global`, so Git does not read `~/.config/git/ignore`. Git's credential helper is git-credential-manager. Global `filter.lfs.required=true` is set.
- Root-owned leftovers in `/usr/local`: `bin/npm`, `npx`, `corepack`, `neovim-node-host`, `pip` and three modules under `lib/node_modules`.
- Other leftovers: `~/.pyenv` (242 MB), `~/Library/pnpm` (3.3 GB), `~/go/bin/shfmt`, an empty `~/.config/moshi`, dead `~/.zprofile` and `~/.zshrc` in the home folder (never read, because `ZDOTDIR` is set), and binaries in `~/.local/bin` owned by no manager: agy, obscura, obscura-worker, ori, pim, pi, glove80-flash, cua-driver.
- Apps outside every manager: Docker Desktop, Postman, Shottr, VS Code, T3 Code.
- Remote Login is off. No Moshi tooling and no opencode install were found.
- Rust stable on the Mac is already 1.100.1.
- `brew outdated`: 138 (124 formulae, 14 casks). Only 19 formulae are Brewfile entries. 40 are their dependencies. 65 belong to things outside the Brewfile.
- The mise registry lists these Brewfile CLIs: tmux, starship, fzf, ripgrep, fd, bat, eza, bottom, fastfetch, gh, lazygit, lazydocker, gopass, cmake, azure-cli, uv, node. It does not list openssl or wget.
- 35 Homebrew leaves, 12 casks and 8 taps sit outside the Brewfile. They are listed with their dispositions in [mac-homebrew.md](mac-homebrew.md).
- Broken cask receipts: hiddenbar and vscodium are registered but their apps are missing. Ghostty is in the Brewfile but was installed by hand.
- Homebrew copies of tools mise also provides: node 26.0.0, uv 0.11.18, pnpm and yarn (through corepack). Also in Homebrew: deno and pipx, which owns cookiecutter and litellm. Other formulae need python@3.13 (azure-cli) and python@3.14 (semgrep, pipx).
- Other copies: uv tool `ruff` 0.15.15, `~/.local/bin/herdr`, `/usr/local` npm 11.1.0 and corepack 0.30.0 with no Node, a dangling `/usr/local/bin/pip`.
- npm globals in `~/.local`: dsh, copilot, codex, qmd 2.8.3, dmux, lat.md, prime-agent. uv tools: apple-mailbox-mcp, entra-mcp, gh-insights, ruff. prime-agent needs Python 3.11, provided by uv-managed CPython 3.11.15.
- VS Code's global Python selection points at mise Python 3.14.5, which mise is about to prune.
- Leftovers: SwiftBar Application Support folder and prefs, `sketchybar-app-font.ttf`. Glance config is linked but no Glance binary exists.
- Stale PATH root cause: T3 Code runs `zsh -ilc` once at launch and caches the result in `~/.t3/userdata/shell-environment-cache.json`. Claude desktop does the same. `mise activate` at `common/zsh/.zshrc:138` puts version-specific install folders on PATH, so the snapshot freezes paths the next upgrade deletes.
- Broken project venvs: at least eight point at a Python that no longer exists, including `ai-gateway-demo`, `dbconnect`, the Phoenix project and four under `~/dev/mlops`. The owner does not need them rebuilt.

LaunchAgents and where each comes from:

| Label | Depends on | Source |
|---|---|---|
| local.mcp.notes, local.mcp.sharepoint-mcp, local.mcp.teams-browser | `/opt/homebrew/bin/uv` | Generated by `~/.dotfiles-agents/bin/agentsync/serve.py`. A sync overwrites hand edits |
| com.msetsma.personal-agent.watch | `/opt/homebrew/bin/uv` | `~/dev/personal-agent/launchd/` |
| com.specparser.phoenix | `/opt/homebrew/bin/uvx`, and a cached env on a deleted python@3.12 keg | `~/dev/hedbeeeeerg/parsing/scripts/run/phoenix_service.sh` |
| local.qmd.notes (port 8181), local.qmd.notes-embed | `~/.local/bin/qmd` (npm global) on mise Node | Hand-written, in no repo |
| com.msetsma.entra-cache-refresh | uv tool `entra` | `~/.dotfiles/macos/launchagents` |
| com.email-mcp.fts | a Python inside `~/.cache/uv/archive-v0` | Written by apple-mailbox-mcp itself |
| local.aerospace-watch | `/bin/bash`, script in `~/.cache` | Hand-written, in no repo |

Claude MCP servers in `~/.claude.json` on the Mac use Homebrew `uv` (databricks, browser) and `npx` (azure-devops, azure, context7).

## `~/.dotfiles-agents`

- What it is: a catalog (`catalog/`) of MCP servers, skills, skill packs, plugins, hooks and instructions, and a Python engine that renders it into Claude Code, Claude Desktop, Codex, opencode, Antigravity and pi. opencode is being removed. It also holds the Python gate and the global Git hooks. Custom servers are separate repos cloned into the gitignored `vendor/`. Per-machine values live in the ignored `catalog/local.toml`. Both repos are public.
- Mac copy: clean at `784c28b`, one commit behind `origin/main`. `vendor/notes-mcp`, `vendor/sharepoint-mcp` and `vendor/teams-mcp` are 2, 3 and 3 commits ahead of `origin main` and 0 behind.
- Windows copy: clean at `08bc694`, equal to `origin/main`. The ignored `catalog/local.toml` is in use. `vendor/` holds `notes-mcp` and `obscura-facade`.
- Every Homebrew path it generates comes from `catalog/paths.toml:9-10` (`npx`, `uv`), `catalog/paths.toml:19` (`SERVE_PATH`), `catalog/clients.toml:98` (`inject_path`), and the defaults in `bin/agent-sync:7` and `bin/agent-update:6`. `AGENTS.md:151-229` documents the Homebrew path.
- The Windows `catalog/local.toml` maps `node` to a Scoop `nodejs` folder that does not exist.
- Live hooks: `~/.claude/settings.json` holds exactly the two catalog `clean-python` hooks on both machines. `~/.codex/hooks.json` on Windows has none.
- Profiles: Windows selects Claude Code, Claude Desktop, Codex and Antigravity and excludes the `work` and `macos` tags. The Mac selects Claude Code, Claude Desktop and pi and excludes `personal`.
