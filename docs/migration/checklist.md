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
| Python 3.14 | ☑ **mise** | ☐ **mise** |
| Python 3.13 (two projects pin it) | ☑ **mise** | |
| Go 1.26 | ☑ **mise** | ☐ **mise** |
| Node 26 | ☑ **mise** | ☑ **mise** |
| Rust stable | ☑ **mise** (drives rustup) | ☐ **mise** (drives rustup) |
| Bun | ☑ **mise** | ☐ **mise** |
| uv | ☑ **mise** | ☑ **mise** |
| ruff | ☑ **mise** | ☐ **mise** |
| corepack (supplies pnpm and yarn) | ☑ **mise** | ☐ **mise** |
| Terraform | | ☐ **mise** |
| Lua 5.1 | ✗ removed | ✗ removed |

## Shells and prompt

| Tool | Windows | Mac |
|---|---|---|
| Nushell | ✗ removed | |
| PowerShell 7 | ☐ **mise** installed. The standalone copy goes with `admin-step6.ps1` | |
| zsh | | ☐ Manual (ships with macOS) |
| Starship | ☑ **mise** | ☐ **mise** ← Homebrew |
| zoxide | ✗ removed | |
| carapace (tab completion for commands) | ☑ **mise** | |
| vivid (file colours for listings) | ☑ **mise** | |
| tmux | | ✗ removed |

## Command-line tools

| Tool | Windows | Mac |
|---|---|---|
| bat | ☑ **mise** | ☐ **mise** ← Homebrew |
| eza | ☑ **mise** | ☐ **mise** ← Homebrew |
| fd | ☑ **mise** | ☐ **mise** ← Homebrew |
| fzf | ☑ **mise** | ☐ **mise** ← Homebrew |
| ripgrep | ☑ **mise** | ☐ **mise** ← Homebrew |
| fastfetch | ☑ **mise** | ☐ **mise** ← Homebrew |
| bottom | ☑ **mise** | ☐ **mise** ← Homebrew |
| gh | ☑ **mise** | ☐ **mise** ← Homebrew |
| lazygit | ☑ **mise** | ☐ **mise** ← Homebrew |
| lazydocker | ☑ **mise** | ☐ **mise** ← Homebrew |
| d2 | ☑ **mise** | ☐ **mise** ← Homebrew |
| jq | | ☐ **mise** ← Homebrew |
| yazi | ✗ removed | ✗ removed |
| just | ☑ **mise** | |
| typos | ☑ **mise** | |
| shellcheck | ☑ **mise** | ☐ **mise** (new) |
| gitleaks | ☑ **mise** | ☐ **mise** ← Homebrew |
| golangci-lint | ☑ **mise** | ☐ **mise** (new) |
| coreutils | ☑ **mise** | ☐ **mise** (new) |
| cmake | ✗ removed | ☐ **mise** ← Homebrew |
| gcc | ✗ removed | |
| make | ☐ Scoop until step 9, then ✗ removed | |
| 7zip | ☐ Scoop, try mise | |
| nmap | ☐ Scoop | |
| wget, wget2 | ☐ Scoop | ✗ removed |
| cacert | ☐ Scoop | |
| dark | ☐ Scoop | |
| tinynvidiaupdatechecker | ☐ Scoop | |
| git-lfs | ☑ **mise** | ☐ **mise** ← Homebrew |
| tflint | | ☐ **mise** ← Homebrew cask |
| cloudflared | | ✗ removed |
| llmfit | | ☐ **mise** ← Homebrew |
| imagemagick | | ✗ removed |
| ghostscript | | ✗ removed |
| openssl | | ☐ Homebrew |

## Work and agent tools

| Tool | Windows | Mac |
|---|---|---|
| beads (`bd`) | ☑ **mise** | ☐ **mise** |
| qmd | ☑ **mise** | ☑ **mise** |
| Bitwarden CLI (`bw`) | ☑ **mise** | |
| claude-agent-acp | ✗ removed | |
| databricks CLI | | ☐ **mise** ← Homebrew |
| azure-functions-core-tools (`func`) | | ☐ **mise** ← Homebrew |
| azure-cli (`az`) | | ☐ Homebrew, with its Python 3.13 |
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
| Ghostty | | ☐ Homebrew (adopt the hand install) |
| komorebi, whkd, yasb | ☐ Scoop, try mise | |
| AutoHotkey | ✗ removed | |
| AeroSpace | | ☐ Homebrew |
| VS Code | ☐ Scoop | ☐ Manual, see gaps |
| Obsidian | ☐ Scoop | ☐ Homebrew |
| LocalSend | ☑ **mise** | ☐ Homebrew |
| Bitwarden app | | ☐ Homebrew |
| Capso | | ☐ Homebrew |
| iMCP | | ☐ Homebrew |
| git-credential-manager | | ☐ Homebrew |
| Raycast | | ☐ Manual, kept out of the repo on purpose |
| Glance | ☐ Manual, with its scheduled task | |
| Docker Desktop | ☐ Manual | ☐ Manual |
| Git | ☐ Scoop ← standalone installer | ☐ Manual, see gaps |
| Visual Studio 2022 build tools | ☐ Manual | |
| VS 2019 build tools, Chocolatey | ✗ removed | |

## Fonts

| Font | Windows | Mac |
|---|---|---|
| JetBrains Mono Nerd Font | ☑ Scoop | ☐ Homebrew |
| Fira Code Nerd Font | ☑ Scoop (two packages) | ☐ Homebrew |
| Hack Nerd Font | ☑ Scoop | ☐ Homebrew |
| Fira Code (plain) | ☑ Scoop, added to the manifest | |

## The managers themselves

| Tool | Windows | Mac |
|---|---|---|
| mise | ☐ Manual, standalone, `mise self-update` | ☐ Manual, standalone ← Homebrew |
| Scoop | ☐ Manual | |
| Homebrew | | ☐ Manual |
| rustup | ☐ Manual, driven by mise | ☐ Manual, driven by mise |
| Dotter | ☐ **mise**, until step 5 decides | ☐ **mise**, until step 5 decides |

## Removed

| What | Windows | Mac |
|---|---|---|
| Neovim and helpers (tree-sitter, luarocks, stylua, lua) | ☑ gone | ☐ gone |
| Herdr, with its config and session data | ☑ gone | ☐ gone |
| tmux and its config | | ☐ gone |
| zoxide and its keybinds | ☑ gone | |
| Nushell and its config | ☑ gone | |
| graphviz, sccache, AutoHotkey, yazi, claude-agent-acp | ☑ gone | |
| The uv tool entra-mcp | ☑ gone | |
| npm wrappers in `%APPDATA%\npm` | ☑ gone | |
| Chocolatey and the VS 2019 build tools | ☐ gone (`admin-step6.ps1`) | |
| cloudflared, imagemagick, ghostscript, cookiecutter, gh-insights | | ☐ gone |
| The `local.aerospace-watch` job and its script | | ☐ gone |
| opencode leftovers | ☐ gone | ☐ gone |
| Moshi, its logon entry and folders | ☑ gone | |
| OpenSSH server, both firewall rules, the default-shell registry value | ☐ gone (`admin-step2.ps1`) | |
| WSL `Ubuntu` distro | ☑ gone | |
| Rust 1.92.0 and 1.100.1 toolchains | ☑ gone | |
| Extra mise versions (go 1.27.5, python 3.15.0, 3.12.16) | ☑ gone | |
| Standalone Obsidian | ☑ gone | |
| Old JetBrainsMono installer, standalone PowerShell 7 | ☐ gone (`admin-step6.ps1`) | |
| Old copy of every tool that moved | ☐ gone | ☐ gone |
| Homebrew uv and node | | ☑ gone |
| Homebrew mise, pnpm, yarn | | ☐ gone |
| pipx, litellm, the uv tool copy of ruff | | ☐ gone |
| gopass and gnupg | | ☐ gone |
| ccusage, ghcup and `~/.ghcup`, SuperCollider | | ☐ gone |
| Casks kap, github, sf-symbols, snip | | ☐ gone |
| The formulae listed for removal in [mac-homebrew.md](mac-homebrew.md) | | ☐ gone |
| Root-owned npm leftovers in `/usr/local` | | ☐ gone |
| SwiftBar and SketchyBar leftovers, Hermes | | ☐ gone |

## Background jobs on the Mac

Each must be loaded and answer a real request.

| Job | Runs on |
|---|---|
| ☑ local.mcp.notes, local.mcp.sharepoint-mcp, local.mcp.teams-browser | mise `uv` |
| ☑ local.qmd.notes, local.qmd.notes-embed | mise `qmd`, plists in `macos/launchagents` |
| ☑ com.msetsma.personal-agent.watch | mise `uv` |
| ☑ com.msetsma.entra-cache-refresh | uv tool `entra`, Homebrew `az` |
| ☑ com.specparser.phoenix | mise `uvx`, uv-managed Python 3.12 |
| ☐ com.email-mcp.fts | uv tool Python |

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
| Deploy preview shows nothing pending | ☐ | ☐ |
| `~/.config/git/ignore` holds the base ignore and `core.excludesfile` is unset | ☐ | ☐ |
| A fresh shell starts without errors | ☐ PowerShell | ☐ zsh |
| A second setup run installs nothing | ☐ | ☐ |
| `update` run twice in a row changes nothing the second time | ☐ | ☐ |

## Gaps: installed but not yet given an owner

These exist on the machine and no row above covers them. Each needs a decision in step 6.

| Item | Machine | Today | Question |
|---|---|---|---|
| cargo-update, zoetrope | Windows | Cargo | Move to the mise `cargo:` backend or remove |
| npm globals dsh, copilot, codex, dmux, lat.md, prime-agent | Mac | npm global under mise Node | Move each to mise `npm:` or remove |
| obscura, obscura-worker, ori, pim, pi, glove80-flash, cua-driver | Mac | Loose binaries in `~/.local/bin` | Owner: leave them. A new Mac is coming and they get reinstalled there if needed |
| VS Code, Postman, Shottr, T3 Code | Mac | Installed by hand | Homebrew cask or a README line |
| `~/.pyenv` (242 MB), `~/Library/pnpm` (3.3 GB), `~/go/bin/shfmt` | Mac | Leftovers | Delete |
| Glance config with no Glance binary | Mac | Linked by Dotter | Drop the mappings or install Glance |

## Gaps: not checked at all

Nobody has looked at these. They are listed so they are not mistaken for covered.

| Item | Why it matters |
|---|---|
| The full list of installed programs on Windows | Only Scoop, mise, Cargo, npm and uv were walked. Anything from a plain installer is missing from this table, for example browsers, Tailscale and Portmaster |
| The Mac App Store and apps dragged into `/Applications` | Only Homebrew casks and the few apps the reviewer noticed are listed |
| Which Git the Mac uses | Apple's, Homebrew's or another. It decides who updates it |
| carapace and vivid on the Mac | They are in the Windows manifest. Nobody checked whether the Mac has them |
| Tailscale on either machine | Moshi used it. With Moshi and the SSH server gone it may have no purpose |
| Native Linux | It stays a supported target but has no inventory and no test machine |
| VS Code extensions, browser extensions, Claude plugins | No manager and no list |
| Work-managed software on the Mac, such as the Netskope client | Not ours to manage, but it affects certificates and network access |
| How manual apps get updated | `update` covers mise, Scoop, Homebrew, uv, Cargo and the agents repo. It does not cover anything marked Manual |
