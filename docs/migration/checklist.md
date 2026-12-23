# Ownership checklist

Part of the [migration plan](../migration-plan.md). One row per tool, one column per machine. Tick a box when the tool is installed by the owner shown and the old copy is gone.

## How to read it

| Cell | Meaning |
|---|---|
| ☐ **mise** | mise owns it already |
| ☐ **mise** ← Scoop | Moves to mise. The source after the arrow is where it lives today |
| ☐ **mise** (new) | Not on this machine today. Added at the owner's request |
| ☐ Scoop, ☐ Homebrew, ☐ uv, ☐ Cargo | That manager owns it |
| ☑ | Done and checked on that machine |
| ☐ Manual | No manager. Installed and updated by hand, with one README line |
| ✗ removed | Being removed from this machine |
| (blank) | Not on this machine. Do not install it there |

Every "← " move is unproven until the install has been tried on that machine. If mise cannot install it, the tool stays where it is and this table is corrected.

A tool marked "try mise" stays with its current owner unless an explicit mise backend installs it.

## How to check

| What | Windows | Mac |
|---|---|---|
| mise tools | `mise ls --current`, `mise ls --missing` | same |
| Where a command comes from | `(Get-Command <name>).Source` | `which -a <name>` |
| Platform manager | `scoop list` | `brew leaves`, `brew list --cask` |
| uv tools | `uv tool list` | same |
| Cargo tools | `cargo install --list` | same |
| Everything | `mise run doctor` | same |

## Languages and runtimes

| Tool | Windows | Mac |
|---|---|---|
| Python 3.14 | ☑ **mise** | ☑ **mise** |
| Python 3.13 (two projects pin it) | ☑ **mise** | |
| Go 1.26 | ☑ **mise** | ☑ **mise** |
| Node 26 | ☑ **mise** | ☑ **mise** |
| Rust stable | ☑ **mise** (drives rustup) | ☑ **mise** (drives rustup) |
| Bun | ☑ **mise** | ☑ **mise** |
| uv | ☑ **mise** | ☑ **mise** |
| ruff | ☑ **mise** | ☑ **mise** |
| corepack (supplies pnpm and yarn) | ☑ **mise** | ☑ **mise** |
| Terraform | | ☑ **mise** |
| Lua 5.1 | ✗ removed | ✗ removed |

## Shells and prompt

| Tool | Windows | Mac |
|---|---|---|
| Nushell | ✗ removed | |
| PowerShell 7 | ☐ **mise** installed. The standalone copy goes with `admin-remove-pwsh7.ps1` | |
| zsh | | ☑ Manual (ships with macOS) |
| Starship | ☑ **mise** | ☑ **mise** |
| zoxide | ✗ removed | |
| carapace (tab completion for commands) | ☑ **mise** | (not on the Mac, checked) |
| vivid (file colours for listings) | ☑ **mise** | (not on the Mac, checked) |
| tmux | | ✗ removed |

## Command-line tools

| Tool | Windows | Mac |
|---|---|---|
| bat | ☑ **mise** | ☑ **mise** |
| eza | ☑ **mise** | ☑ **mise** |
| fd | ☑ **mise** | ☑ **mise** |
| fzf | ☑ **mise** | ☑ **mise** |
| ripgrep | ☑ **mise** | ☑ **mise** |
| fastfetch | ☑ **mise** | ☑ **mise** |
| bottom | ☑ **mise** | ☑ **mise** |
| gh | ☑ **mise** | ☑ **mise** |
| lazygit | ☑ **mise** | ☑ **mise** |
| lazydocker | ☑ **mise** | ☑ **mise** |
| d2 | ☑ **mise** | ☑ **mise** |
| jq | | ☑ Homebrew. Its mise shim would shadow the `/usr/bin/jq` macOS ships |
| yazi | ✗ removed | ✗ removed |
| just | ☑ **mise** | |
| typos | ☑ **mise** | |
| shellcheck | ☑ **mise** | ☑ **mise** (new) |
| gitleaks | ☑ **mise** | ☑ **mise** |
| golangci-lint | ☑ **mise** | ☑ **mise** (new) |
| coreutils | ☑ **mise** (`cargo:`) | ☐ Cargo (new, not installed yet). mise's cargo backend cannot set `features = "macos"` per OS, and aqua ships about 100 shims that shadow system commands |
| cmake | ✗ removed | ☑ **mise** (`aqua:Kitware/CMake`) |
| gcc | ✗ removed | |
| make | ✗ removed | |
| 7zip | ☐ Scoop, try mise | |
| nmap | ☐ Scoop | |
| wget, wget2 | ☐ Scoop | (was not installed) |
| cacert | ☐ Scoop | |
| dark | ☐ Scoop | |
| tinynvidiaupdatechecker | ☐ Scoop | |
| git-lfs | ☑ **mise** | ☑ **mise** |
| tflint | | ☑ **mise** |
| cloudflared | | ✗ removed |
| llmfit | | ☑ **mise** |
| imagemagick | | ✗ removed |
| ghostscript | | ✗ removed |
| openssl | | ☑ Homebrew |

## Work and agent tools

| Tool | Windows | Mac |
|---|---|---|
| beads (`bd`) | ☑ **mise** | ☑ **mise** |
| qmd | ☑ **mise** | ☑ **mise** |
| Bitwarden CLI (`bw`) | ☑ **mise** | |
| claude-agent-acp | ✗ removed | |
| databricks CLI | | ☑ **mise** |
| azure-functions-core-tools (`func`) | | ☑ **mise** |
| azure-cli (`az`) | | ☑ Homebrew, with its Python 3.13 |
| entra-mcp | ✗ removed | ☑ uv, an editable install owned by the `build` step in `~/.dotfiles-agents/catalog/mcp/entra-mcp.toml` |
| apple-mailbox-mcp | | ☐ uv |
| gh-insights | | ✗ removed |
| cookiecutter | | ✗ removed |
| Claude Code, Codex | ☐ Manual, each updates itself | ☐ Manual, each updates itself |
| Antigravity (`agy`) | ☐ Manual | ☐ Manual |

## Apps, terminals and window managers

| Tool | Windows | Mac |
|---|---|---|
| WezTerm nightly | ☐ Scoop | ✗ removed |
| Ghostty | | ☑ Homebrew (adopted) |
| komorebi, whkd, yasb | ☐ Scoop, try mise | |
| AutoHotkey | ✗ removed | |
| AeroSpace | | ☑ Homebrew |
| VS Code | ☐ Scoop | ☐ Homebrew cask, adopts the hand-installed app |
| Obsidian | ☐ Scoop | ☑ Homebrew |
| LocalSend | ☑ **mise** | ☑ Homebrew |
| Bitwarden app | | ☑ Homebrew |
| Capso | | ☑ Homebrew |
| iMCP | | ☑ Homebrew |
| git-credential-manager | | ☑ Homebrew |
| Raycast | | ☐ Manual, kept out of the repo on purpose |
| Glance | ☐ Manual, with its scheduled task | |
| Docker Desktop | ☐ Manual | ☐ Manual |
| Git | ☐ Scoop ← standalone installer | ☐ Manual: Apple Git 2.54.0 from the Command Line Tools |
| Visual Studio 2022 build tools | ☐ Manual | |
| VS 2019 build tools, Chocolatey | ✗ being removed | |

## Fonts

| Font | Windows | Mac |
|---|---|---|
| JetBrains Mono Nerd Font | ☑ Scoop (two packages; the yasb bar needs the Propo one) | ☑ Homebrew |
| Fira Code Nerd Font | ☑ Scoop (two packages) | ☑ Homebrew |
| Hack Nerd Font | ☑ Scoop | ☑ Homebrew |
| Fira Code (plain) | ☑ Scoop, added to the manifest | |

## The managers themselves

| Tool | Windows | Mac |
|---|---|---|
| mise | ☐ Manual, standalone, `mise self-update` | ☑ Manual, standalone in `~/.local/bin`, `mise self-update` |
| Scoop | ☐ Manual | |
| Homebrew | | ☐ Manual |
| rustup | ☐ Manual, driven by mise | ☐ Manual, driven by mise |
| Dotter | ☑ Removed: mise `[dotfiles]` deploys the configs, Dotter uninstalled | ☑ Removed: mise `[dotfiles]` deploys the configs, Dotter uninstalled ([Mac result](dotter-poc.md#mac-result)) |

## Removed

| What | Windows | Mac |
|---|---|---|
| Neovim and helpers (tree-sitter, luarocks, stylua, lua) | ☑ gone | ☐ gone |
| Herdr, with its config and session data | ☑ gone | ☐ gone |
| tmux and its config | | ☐ gone |
| zoxide and its keybinds | ☑ gone | |
| Nushell and its config | ☑ gone | |
| graphviz, sccache, AutoHotkey, yazi, claude-agent-acp | ☑ gone | |
| zoetrope and cargo-update, with the Cargo step in `update` | ☑ gone | |
| duckyPad Configurator Test and duckyPad F2 spike | ☑ gone | |
| Scoop leftovers: autohotkey, bat, luarocks, localsend, python313 | ☑ gone | |
| AU05 Companion starts from `%LOCALAPPDATA%\Programs`, not a T3 worktree | ☑ done | |
| The uv tool entra-mcp | ☑ gone | |
| npm wrappers in `%APPDATA%\npm` | ☑ gone | |
| Chocolatey and the VS 2019 build tools | ☐ gone (`admin-cleanup.ps1`) | |
| cloudflared, imagemagick, ghostscript, cookiecutter, gh-insights | | ☑ gone |
| The `local.aerospace-watch` job and its script | | ☐ gone |
| opencode leftovers | ☐ gone | ☐ gone |
| Moshi, its logon entry and folders | ☑ gone | |
| OpenSSH server, both firewall rules, the default-shell registry value | ☐ gone (`admin-cleanup.ps1`) | |
| WSL `Ubuntu` distro | ☑ gone | |
| Rust 1.92.0 and 1.100.1 toolchains | ☑ gone | |
| Extra mise versions (go 1.27.5, python 3.15.0, 3.12.16) | ☑ gone | |
| Standalone Obsidian | ☑ gone | |
| Old JetBrainsMono installer | ☐ gone (`admin-cleanup.ps1`) | |
| Standalone PowerShell 7 | ☐ gone (`admin-remove-pwsh7.ps1`) | |
| Old copy of every tool that moved | ☐ gone | ☑ gone |
| Homebrew uv and node | | ☑ gone |
| Homebrew mise, pnpm, yarn | | ☑ gone |
| pipx, litellm, the uv tool copy of ruff | | ☑ gone |
| gopass and gnupg | | ☑ gone. `~/.gnupg` and `~/.config/gopass` are left in place |
| ccusage, ghcup and `~/.ghcup`, SuperCollider | | ☑ gone |
| Casks kap, github, sf-symbols, snip | | ☐ gone except sf-symbols: its pkg uninstall needs sudo |
| The formulae listed for removal in [mac-homebrew.md](mac-homebrew.md) | | ☑ gone |
| Root-owned npm leftovers in `/usr/local` | | ☐ gone. Needs sudo: `corepack`, `npm`, `npx`, `neovim-node-host` and `lib/node_modules/{corepack,neovim}` |
| SwiftBar and SketchyBar leftovers, Hermes | | ☑ gone |

## Background jobs on the Mac

Each must be loaded and answer a real request.

| Job | Runs on |
|---|---|
| ☑ local.mcp.notes, local.mcp.sharepoint-mcp, local.mcp.teams-browser | mise `uv` |
| ☑ local.qmd.notes, local.qmd.notes-embed | mise `qmd`, plists in `macos/launchagents` |
| ☑ com.msetsma.personal-agent.watch | mise `uv` |
| ☑ com.msetsma.entra-cache-refresh | uv tool `entra`, Homebrew `az` |
| ☑ com.specparser.phoenix | mise `uvx`, uv-managed Python 3.12 |
| ☑ com.email-mcp.fts | uv tool Python |

## Agent clients, from `~/.dotfiles-agents`

| Check | Windows | Mac |
|---|---|---|
| Clients | Claude Code, Claude Desktop, Codex, Antigravity | Claude Code, Claude Desktop, pi |
| Same MCP servers connect as in the step 0 baseline | ☐ | ☑ |
| Same skills load | ☐ | ☐ |
| The `python-clean` hook fires on a Python edit | ☐ | ☑ |

## Final checks on each machine

| Check | Windows | Mac |
|---|---|---|
| Deploy preview shows nothing pending | ☐ | ☑ |
| `~/.config/git/ignore` holds the base ignore and `core.excludesfile` is unset | ☐ | ☑ |
| A fresh shell starts without errors | ☐ PowerShell | ☑ zsh |
| A second setup run installs nothing | ☐ | ☐ |
| `update` run twice in a row changes nothing the second time | ☐ | ☑ |

## Gaps: installed but not yet given an owner

These exist on the machine and no row above covers them. Each needs a decision in step 6.

| Item | Machine | Today | Question |
|---|---|---|---|
| npm globals dsh, copilot, codex, dmux, lat.md, prime-agent | Mac | npm global under mise Node, prefix `~/.local` (`~/.local/lib/node_modules`, links in `~/.local/bin`). Shell history uses on 21 December: codex 84 (last 8 July), copilot 56 (last 28 July), dsh 3 (last 6 October), dmux 3 (last 11 May), lat 2 (last 6 December), prime-agent 0. A second copilot (273 MB) is left in `/opt/homebrew/lib/node_modules` from Homebrew Node, with `/opt/homebrew/bin/copilot`, beside claudish, codeburn, left-pad and npm | Move each to mise `npm:` or remove |
| obscura, obscura-worker, ori, pim, pi, glove80-flash, cua-driver | Mac | Loose binaries in `~/.local/bin` | Owner: leave them. A new Mac is coming and they get reinstalled there if needed |
| Postman, Shottr, T3 Code | Mac | Installed by hand | Homebrew cask or a README line |
| `~/.pyenv` (242 MB), `~/Library/pnpm` (3.3 GB), `~/go/bin/shfmt` | Mac | Leftovers. `~/.pyenv` holds Python 3.12.9, untouched since March 2025, one `pyenv` in history. `~/Library/pnpm` is the Homebrew pnpm 11 home and store, last written 13 December; mise pnpm is 12. `~/go/bin/shfmt` is v3.11.0 from April 2025, no shell use, last read 20 December. Nothing in the repo references any of them | Delete |
| Glance config with no Glance binary | Mac | Linked by mise `[dotfiles]` | Drop the mappings or install Glance |

## Gaps: not checked at all

Nobody has looked at these. They are listed so they are not mistaken for covered.

| Item | Why it matters |
|---|---|
| The full list of installed programs on Windows | Checked 23 December: installers, Store apps, PATH, autostart, scheduled tasks, services. Everything from a plain installer updates itself or is a driver or game, so it counts as Manual. No dead PATH entries |
| The Mac App Store and apps dragged into `/Applications` | Only Homebrew casks and the few apps the reviewer noticed are listed |
| Which Git the Mac uses | Checked 21 December: Apple Git 2.54.0 (Apple Git-157) at `/usr/bin/git`, updated with the Command Line Tools. No Homebrew Git |
| carapace and vivid on the Mac | Checked 21 December: neither is installed, nor are just and typos |
| Tailscale on the Mac | Moshi used it. The PC keeps it for now (decided 2026-12-23) |
| Native Linux | It stays a supported target but has no inventory and no test machine |
| VS Code extensions, browser extensions, Claude plugins | No manager and no list |
| Work-managed software on the Mac, such as the Netskope client | Not ours to manage, but it affects certificates and network access |
| How manual apps get updated | `update` covers mise, Scoop, Homebrew, uv, Cargo and the agents repo. It does not cover anything marked Manual |
