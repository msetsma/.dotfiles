# Expected inventory after the migration

Part of the [migration plan](../migration-plan.md). Use it as a checklist when the run is finished. Each machine has its own list. A tool on one list is not expected on the other.

Sources: `common/mise/config.toml`, `windows/scoop.json`, `Brewfile`, `uv-tools.txt`, the audits in [state.md](state.md) and the choices in [decisions.md](decisions.md). "To prove" means mise lists the tool but the install has not been tried on that machine. If it fails there, the tool stays with Scoop or Homebrew and this list is corrected.

## How to check

| What | Windows | Mac |
|---|---|---|
| mise tools | `mise ls --current` and `mise ls --missing` (empty) | same |
| Where a command comes from | `(Get-Command <name>).Source` | `which -a <name>` |
| Platform manager | `scoop list` | `brew leaves` and `brew list --cask` |
| uv tools | `uv tool list` | same |
| Everything | `mise run doctor` | same |

Every mise tool must resolve to the mise shims folder, and no second copy may appear on PATH.

## Windows PC

**mise, already there**

- [ ] python 3.14 (plus 3.13 for two projects)
- [ ] go 1.26
- [ ] node 26
- [ ] rust stable
- [ ] bun
- [ ] uv
- [ ] ruff
- [ ] beads (`bd`)
- [ ] corepack
- [ ] Bitwarden CLI (`bw`)
- [ ] claude-agent-acp
- [ ] qmd

**mise, moving from Scoop (to prove)**

- [ ] Nushell (`nu`)
- [ ] Starship
- [ ] zoxide
- [ ] carapace
- [ ] vivid
- [ ] bat
- [ ] eza
- [ ] fd
- [ ] fzf
- [ ] ripgrep (`rg`)
- [ ] yazi
- [ ] fastfetch
- [ ] gh
- [ ] lazygit
- [ ] just
- [ ] typos
- [ ] shellcheck
- [ ] gitleaks
- [ ] golangci-lint
- [ ] d2
- [ ] LocalSend, through `github:localsend/localsend`

**mise, moving from elsewhere (to prove)**

- [ ] PowerShell 7 (`pwsh`), from the standalone installer
- [ ] bottom (`btm`) and coreutils, from Cargo

**Scoop** (each is checked against mise in step 6 and moves if mise can install it)

- [ ] 7zip
- [ ] autohotkey
- [ ] cacert
- [ ] dark
- [ ] komorebi
- [ ] whkd
- [ ] yasb
- [ ] nmap
- [ ] make (until step 9)
- [ ] wget and wget2
- [ ] obsidian
- [ ] vscode
- [ ] wezterm-nightly
- [ ] Fonts: FiraCode-NF, FiraCode-NF-Mono, JetBrainsMono-NF
- [ ] Git, adopted from the standalone installer

**uv tools**

- [ ] entra-mcp

**Outside every manager** (one README line each)

- [ ] mise itself, standalone, updated by `mise self-update`
- [ ] Scoop
- [ ] Glance, with its scheduled task
- [ ] Docker Desktop
- [ ] Visual Studio 2022 build tools
- [ ] rustup, which mise drives

**Gone**

Neovim and its helpers (tree-sitter, luarocks, stylua, lua, lua51), gcc, cmake, Herdr, the SSH server, the WSL `Ubuntu` distro, Moshi, the Scoop copies of every tool that moved, standalone Obsidian, the old JetBrainsMono installer, Rust 1.92.0 and 1.100.1, extra mise versions.

**Still to place in the step 6 table**

graphviz, firacode and tinynvidiaupdatechecker (in Scoop, outside the manifest). Cargo installs cargo-update, sccache and zoetrope. Chocolatey and the VS 2019 build tools.

## Mac

**mise, already there**

- [ ] python 3.14
- [ ] go 1.26
- [ ] node 26
- [ ] rust stable
- [ ] bun
- [ ] uv
- [ ] ruff
- [ ] terraform
- [ ] beads (`bd`)
- [ ] corepack, which also supplies pnpm

**mise, moving from Homebrew (to prove)**

- [ ] tmux
- [ ] Starship
- [ ] fzf
- [ ] ripgrep (`rg`)
- [ ] fd
- [ ] bat
- [ ] eza
- [ ] bottom (`btm`)
- [ ] fastfetch
- [ ] gh
- [ ] lazygit
- [ ] lazydocker
- [ ] gopass
- [ ] cmake
- [ ] databricks (`databricks-cli`)
- [ ] jq
- [ ] azure-functions-core-tools (`func`)
- [ ] cloudflared
- [ ] d2
- [ ] llmfit

**mise, moving from npm globals**

- [ ] qmd

**Homebrew**

- [ ] aerospace (cask)
- [ ] ghostty (cask)
- [ ] localsend (cask)
- [ ] Fonts: JetBrains Mono, Hack and Fira Code Nerd Fonts
- [ ] openssl
- [ ] azure-cli
- [ ] imagemagick and ghostscript

**uv tools**

- [ ] apple-mailbox-mcp
- [ ] entra-mcp
- [ ] gh-insights
- [ ] cookiecutter and litellm, moved from pipx

**Outside every manager**

- [ ] mise itself, standalone
- [ ] Homebrew
- [ ] Raycast, kept out of the repo on purpose

**Background jobs that must still answer a real request**

- [ ] local.mcp.notes, local.mcp.sharepoint-mcp, local.mcp.teams-browser
- [ ] local.qmd.notes and local.qmd.notes-embed
- [ ] com.msetsma.personal-agent.watch
- [ ] com.msetsma.entra-cache-refresh
- [ ] com.specparser.phoenix
- [ ] com.email-mcp.fts
- [ ] local.aerospace-watch

**Gone**

Neovim and its helpers, lua, Herdr, Homebrew's mise, uv, node, pnpm and yarn, the uv tool copy of ruff, pipx, ccusage, ghcup and `~/.ghcup`, the Homebrew tools listed for removal in [mac-homebrew.md](mac-homebrew.md), SwiftBar and SketchyBar leftovers, Hermes.

**Still to place in the step 6 table**

npm globals dsh, copilot, codex, dmux, lat.md and prime-agent. The seven taps outside the Brewfile.

## Both machines, from `~/.dotfiles-agents`

- [ ] The same MCP servers connect in each client as in the step 0 baseline, minus opencode
- [ ] The same skills load in each client
- [ ] The `python-clean` hook fires on a Python edit
- [ ] Windows clients: Claude Code, Claude Desktop, Codex, Antigravity
- [ ] Mac clients: Claude Code, Claude Desktop, pi

## Both machines, from this repo

- [ ] Every config in the deploy list is linked, and the preview shows nothing pending
- [ ] `~/.config/git/ignore` holds the base global ignore
- [ ] A fresh shell starts without errors: PowerShell and Nushell on Windows, zsh on the Mac
