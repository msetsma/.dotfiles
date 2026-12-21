# Migration plan: mise-first ownership and a safe blanket update

Written 21 December 2026, revised the same day after an independent audit, and revised again after the owner's review of that audit. This is the working document for the migration. A new session should be able to start from this file alone.

It covers two repositories: `~/.dotfiles` (this one) and `~/.dotfiles-agents`. They stay separate.

## Goal

mise owns every tool it can install. Scoop and Homebrew own only what mise cannot. One `update` command brings everything current on both machines without breaking them. The Python sync engine in `~/.dotfiles-agents` is replaced by mise where mise can reproduce its behaviour.

Configuration is deployed by Dotter today. Whether mise dotfiles replaces Dotter is decided by the proof of concept in step 5.

## Standing rules

- Both repos live on `main` at `msetsma/.dotfiles` and `msetsma/.dotfiles-agents`. Follow each repo's `AGENTS.md`. Commit and push only when asked. No em or en dashes in prose, comments or commit messages.
- Windows PC is `mitch-pc`. Mac is `APF1YN4YGV37`, reached through the linked T3 Code environment. Test Mac changes on the Mac.
- A move changes who owns a tool, never which machine has it. Do not install on one machine something that is only on the other. Do not state that something is installed without having checked it on that machine.
- The machines do not need identical software. Keep Raycast installed on the Mac and out of the repo. SketchyBar and SwiftBar are not used.
- A service or config that depends on a non-mise copy of a tool may break during this work and be fixed later. That is accepted. Everything else that works today should keep working.
- Never print credentials. Compare secret-bearing files (client configs with `Authorization` headers, the `local.mcp.*` plists) only in redacted form, and use synthetic values in prototypes.
- Never run two update checks at once. Scoop races on a Git ref.
- Refresh the state before each step. The "Verified state" section is a snapshot and has already drifted once.
- Ask before anything that cannot be undone: deleting application data, uninstalling an application that holds user state, pushing unpublished commits, deleting a directory that holds untracked or ignored files.
- Do not discard the uncommitted and untracked work in the Windows copy of `~/.dotfiles-agents`, its ignored `catalog/local.toml`, or the unpushed commits in the Mac `vendor/` repos. A clean parent repo says nothing about ignored nested repos.

## Ownership rule

1. **mise first.** If mise can install it on that platform, mise owns it.
2. **Platform manager second.** Scoop or Homebrew owns what mise cannot install: GUI apps, fonts, system libraries.
3. **No exception for login infrastructure.** Nushell, PowerShell 7, Starship, tmux and the other shell tools move to mise like everything else. What makes that safe is a recovery shell that mise cannot break: Windows PowerShell 5.1 and `cmd` on Windows, the system zsh on the Mac. Everything that launches a shell (sshd, Herdr, WezTerm, Windows Terminal) is repointed at the mise shim before the old copy is removed, and SSH login is tested from a second session while the first stays open. The only things left outside mise are those it cannot install: Git and zsh (not in the registry), terminals, window managers, GUI apps, fonts and compilers.
4. **Manual last.** Anything no manager can install gets one README line saying how to install and update it.
5. **One owner each.** When a tool moves, remove the old copy in the same step, after checking the mise copy resolves and runs.

mise itself is standalone and updates with `mise self-update`. Windows already is (`~/.local/bin/mise.exe`). The Mac gets mise from Homebrew today and moves in step 6.

Version policy: CLIs track `latest`. Python, Node and Go keep release lines, because crossing a line invalidates virtual environments. `update` announces when a new line exists.

Path policy: every breakage found so far was a version-specific path saved somewhere that outlived the version. Long-lived things may reference only stable paths: mise shims first (they are real `.exe` files on Windows), Scoop `current` for what stays in Scoop, uv-managed Python.

## Decisions made

- mise-first ownership as written above, with mise removed from Homebrew.
- Neovim is scrapped on both machines. Its config stays in Git history.
- No hold list. Updates cover everything.
- `~/.dotfiles-agents` is not merged into `~/.dotfiles`. It may be modified.
- The Python sync engine in `~/.dotfiles-agents` is to be replaced by mise.
- Hermes was moved to the Mac Trash on 21 December 2026. Its backups under `~/.dotfiles-backup` and `~/archive` are untouched.
- Be aggressive. When something stands in the way of the rule, remove or change it.
- Login shells and prompt tools go to mise too. See rule 3.
- Old Rust toolchains go, including 1.100.1. au05-companion is moved to the current stable toolchain.
- LocalSend on Windows: remove the Scoop copy and install it through mise. It is not in the registry. `github:localsend/localsend` lists versions and the release has a Windows zip, but the install itself is untested. Autostart must point at a path that survives upgrades. On the Mac it is installed as a Homebrew cask and stays one, because the release is a `.dmg`, which mise cannot install.
- Scoop gcc and cmake are removed, not moved.
- Herdr is owned by mise on both machines. The standalone copies and their updater go, after checking what Moshi launches over SSH.
- Dotter is replaced by mise dotfiles if the step 5 proof of concept passes, with real symlinks on Windows.
- No stale entries. The reconcile helper in step 9 is built, so a removed server, key, hook or skill disappears from every client on the next apply.
- The Python gate stays for now.
- Per-machine values: non-secret choices (which clients, which tags, tool paths) go in a committed file per machine, `mise.<name>.toml`, selected by `MISE_ENV` set once on each machine. Use short role names, not hostnames, because the repo is public. Secrets never go in a file: Keychain on the Mac, user environment variables on Windows. A gitignored `mise.local.toml` holds only private paths that should not be public, such as the notes vault location. A fresh machine then needs one variable and its secrets, nothing copied by hand. How `MISE_ENV` behaves for a GUI client started outside a shell is to be confirmed in step 9.
- opencode is no longer used. Its client entry, its instruction file, its `python-clean.ts` plugin and every other opencode reference leave `~/.dotfiles-agents`. The rest of the Python gate stays.

## Open decisions

2. **Editor.** What replaces `nvim` as `EDITOR` and `VISUAL`. Recommended `code --wait`. Zed is the alternative on Windows.
3. **Extra Homebrew tools on the Mac.** A usage audit ran on the Mac on 21 December 2026. All 28 were installed on request and no other formula needs any of them. Timestamped shell history covers only 11 May to 21 December 2026, so "no use found" is weak for anything installed before May. Recommendation, awaiting confirmation:
   - Move to mise: databricks (as `databricks-cli`, 30 uses, last on 2 December), jq, azure-functions-core-tools (two work Makefiles run `func start`), cloudflared (one demo script), d2 (one README command), llmfit (3 uses). ccusage is not in the registry. Try the npm backend, untested.
   - Already covered: pnpm comes from corepack in mise, so the Homebrew copy just goes.
   - Stay in Homebrew: imagemagick and ghostscript, kept as a pair. mise offers imagemagick only through conda.
   - Remove: semgrep, pulumi, deno, trivy, vhs, nnn, parallel, fabric-ai, tealdeer, broot, yazi, dprint, witr (with the unused `witr-fzf` function), cmake-docs, wget, zellij (37 uses, none since 21 May, config already archived).
   - Remove pipx after moving cookiecutter and litellm to uv tools.
   - Owner to say: ghcup. It manages `~/.ghcup` (GHC 9.10.3), used by the Neovim Tidal plugin, which is going, and by `~/dev/music/Makefile`.
   - LocalSend is on the Mac as the Homebrew cask `localsend`, outside the Brewfile. mise cannot install a `.dmg`, so it stays a cask and is added to the Brewfile.

Decisions 1 and 4 to 9 are settled and listed above. The numbers are kept because later steps refer to them.

## Verified state on 21 December 2026

Windows claims were checked twice, once by the author and once by an independent reviewer. Mac claims come from delegated audits on the Mac and were not re-checked.

### Both machines

- Tracked files clean at `083bbf73af7ab3ab0b79a7069d64c6344af53df2`, equal to `origin/main`. This plan is the only pending change.
- mise 2026.12.11 on both. 2026.12.14 is available.
- `bash scripts/test-migration.sh` passes. `mise run check` passes, and it refreshes Scoop or Homebrew metadata when it runs.
- Locked versions: bun 1.5.0, beads 1.4.0, go 1.26.12, herdr 0.9.5, node 26.15.1, corepack 0.37.0, python 3.14.11, ruff 0.17.8, uv 0.14.0, rust stable. Dotter 0.13.4 is pinned in the root `mise.toml` and is not in the lock. Mac only: terraform 1.17.3. Mac and Linux: lua 5.1. Windows only: Bitwarden CLI 2026.11.2, claude-agent-acp 0.118.1, qmd 2.9.0.
- New release lines exist for Python (3.15) and Go (1.27). Dotter 0.13.5 exists.

### Windows

- The lockfile is not deployed. `mise run preview` shows exactly nine pending links: `common/mise/mise.lock` plus eight files under `common/mise/locks`. `~/.config/mise/config.toml` is a symlink into the repo.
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

### Mac

- Zero pending Dotter changes. `mise.lock` and the lock files are linked. Doctor passes in a fresh login shell.
- mise comes from Homebrew (`/opt/homebrew/bin/mise`). Nothing hardcodes that path.
- `brew outdated`: 138 (124 formulae, 14 casks). Only 19 formulae are Brewfile entries. 40 are their dependencies. 65 belong to things outside the Brewfile.
- The mise registry lists these Brewfile CLIs: tmux, starship, fzf, ripgrep, fd, bat, eza, bottom, fastfetch, gh, lazygit, lazydocker, gopass, cmake, azure-cli, uv, node. It does not list openssl or wget.
- 28 Homebrew leaves sit outside the Brewfile: azure-functions-core-tools@4 broot ccusage cloudflared cmake-docs d2 databricks deno dprint fabric-ai ghcup ghostscript imagemagick jq llmfit nnn parallel pipx pnpm pulumi semgrep tealdeer trivy vhs wget witr yazi zellij. Nine have no exact registry entry: azure-functions-core-tools@4, ccusage, cmake-docs, databricks, fabric-ai, ghostscript, nnn, parallel, wget. The registry is not a complete list of what mise can install.
- Broken cask receipts: hiddenbar and vscodium are registered but their apps are missing. Ghostty is in the Brewfile but was installed by hand.
- Homebrew duplicates of mise tools: node 26.0.0, uv 0.11.18, pnpm, yarn, deno, pipx (owns cookiecutter and litellm). Other formulae need python@3.13 (azure-cli) and python@3.14 (semgrep, pipx).
- Other duplicates: uv tool `ruff` 0.15.15, `~/.local/bin/herdr`, `/usr/local` npm 11.1.0 and corepack 0.30.0 with no Node, a dangling `/usr/local/bin/pip`.
- npm globals in `~/.local`: dsh, copilot, codex, qmd 2.8.3, dmux, lat.md, prime-agent. uv tools: apple-mailbox-mcp, entra-mcp, gh-insights, ruff. prime-agent needs Python 3.11, provided by uv-managed CPython 3.11.15.
- VS Code's global Python selection points at mise Python 3.14.5, which mise is about to prune.
- Leftovers: SwiftBar Application Support folder and prefs, `sketchybar-app-font.ttf`. Glance config is linked but no Glance binary exists.
- Stale PATH root cause: T3 Code runs `zsh -ilc` once at launch and caches the result in `~/.t3/userdata/shell-environment-cache.json`. Claude desktop does the same. `mise activate` at `common/zsh/.zshrc:138` puts version-specific install folders on PATH, so the snapshot freezes paths the next upgrade deletes.
- Broken project venvs: `~/dev/ai-gateway-demo/.venv` and `~/dev/dbconnect/.venv` point at a deleted Homebrew python@3.12.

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

### `~/.dotfiles-agents`

- What it is: a catalog (`catalog/`) of MCP servers, skills, skill packs, plugins, hooks and instructions, and a Python engine that renders it into Claude Code, Claude Desktop, Codex, opencode, Antigravity and pi. opencode is being removed. It also holds the Python gate and the global Git hooks. Custom servers are separate repos cloned into the gitignored `vendor/`. Per-machine values live in the ignored `catalog/local.toml`. Both repos are public.
- Mac copy: clean at `784c28b`. `vendor/notes-mcp`, `vendor/sharepoint-mcp` and `vendor/teams-mcp` have unpushed commits (2, 3 and 3).
- Windows copy: at `db45a82`, two commits behind (the upstream changes touch `AGENTS.md` and `README.md`). Modified: `README.md`, `bin/pygate/ruff.py`, `bin/python_gate.py`. Untracked: `bin/pygate/target_version.py`, `bin/tests/test_pygate_target_version.py`, `catalog/local.toml.bak-hq`. The gate files are not old. They were written on 18 December 2026 and make the gate pass a project's `requires-python` to ruff. Together with the three modified files they are one unfinished change. Only the `.bak-hq` file, from 9 December, is a leftover. Ignored and in use: `catalog/local.toml`. The local README edit may conflict with the upstream rewrite.
- Every Homebrew path it generates comes from `catalog/paths.toml:9-10` (`npx`, `uv`), `catalog/paths.toml:19` (`SERVE_PATH`), `catalog/clients.toml:98` (`inject_path`), and the defaults in `bin/agent-sync:7` and `bin/agent-update:6`. `AGENTS.md:151-229` documents the Homebrew path.
- The Windows `catalog/local.toml` maps `node` to a Scoop `nodejs` folder that does not exist.
- Live hooks: `~/.claude/settings.json` holds exactly the two catalog `clean-python` hooks on both machines. `~/.codex/hooks.json` on Windows has none.
- Profiles: Windows selects Claude Code, Claude Desktop, Codex and Antigravity and excludes the `work` and `macos` tags. The Mac selects Claude Code, Claude Desktop and pi and excludes `personal`.

## Plan

Do the steps in order. Finish and verify each before the next.

### 0. Baseline

Capture this before changing anything, and keep it out of Git:

- Both repos: `git status` including untracked and ignored files, HEAD, and for each Mac `vendor/` repo its HEAD and distance from upstream.
- `mise ls`, `mise ls --missing`, and the dry-run output of `make agent-check` on each machine.
- The MCP servers each client shows as connected, the skills each client loads, and whether the `python-clean` hook fires on a Python edit.
- On the Mac: for each LaunchAgent in the table above, whether it is loaded and whether its service answers a real request with authentication, not only that a port is open.
- Redacted copies of the client configs and the three `local.mcp.*` plists, stored with restricted permissions.

### 1. Finish Windows pinning

- `mise run preview`, confirm only the nine lock links, then `mise run deploy`.
- `mise install`, then `mise ls --current`, `mise run doctor`, `mise run preview`.
- Run `windows/ssh/trust-links.ps1` as administrator, then open an SSH session to confirm the links work there.
- Remove go 1.27.5, python 3.15.0, python 3.12.16 and herdr 0.9.3. Keep python 3.13 and node 26.12.0, which projects pin.
- Run the extras task to refresh `UV_PYTHON_SEARCH_PATH`.
- Check: doctor passes, preview is empty, tracked files are unchanged, fresh PowerShell and Nushell resolve python, go, node, rustc, uv and bd to mise and each reports the locked version, and duckyPad-Configurator selects Python 3.13.

### 2. Scrap Neovim on both machines

- Repo: delete `common/nvim`, the mapping at `.dotter/global.toml:6`, `Brewfile:22-23`, the `scoop.json` entries (neovim, tree-sitter, luarocks, stylua, lua, lua51), the mise `lua` entry, `common/tmux/tmux.conf:227-228`, the entry at `windows/ssh/trust-links.ps1:12`, the Neovim helpers at `windows/wezterm/functions.lua:5-6` and `windows/wezterm/constants.lua:46`, and `neovim` in `scripts/platform.sh:21` and `linux/install-tools.sh`. Update the `AGENTS.md` and `README.md` mentions.
- Replace the editor (decision 2) in `common/zsh/.zshenv:1-2`, `windows/nushell/autoload/00-env.nu:6-7`, `windows/nushell/config.nu:7` (`buffer_editor`, which may need a list form for a command with arguments) and `windows/powershell/conf.d/00-env.ps1:4-5`.
- Keep Scoop `make`. Step 9 still needs it.
- Windows: uninstall those Scoop apps. Remove `~/.config/nvim` and `AppData\Local\nvim-data`. Remove the `neovim-node-host` wrapper in `%APPDATA%\npm`. Leave the npm, npx and vsce wrappers until their owner and users are known.
- Mac: uninstall neovim, tree-sitter-cli, luajit, luv, unibilium, lpeg. Keep the `tree-sitter` library (semgrep uses it). Remove `~/.config/nvim`, `~/.local/share/nvim` (496 MB), `~/.local/state/nvim`, `~/.cache/nvim` and `/usr/local/bin/neovim-node-host` with its module.
- Check: preview and doctor pass on both, and a search for `nvim` in the repo finds only this plan.

### 3. Fix the saved-path breakages

| Problem | Fix | Check |
|---|---|---|
| T3 Code and Claude desktop cache mise install folders | In `.zshrc`, run `mise activate zsh` only when stdin is a terminal, else `mise activate zsh --shims`. Restart both apps. Trace the Windows equivalent | A new agent session's PATH has the shims folder and no `installs/` folder. `node` and `uv` run from mise |
| LocalSend autostart points at a version folder (Windows) | Remove the Scoop copy, install through mise, recreate autostart on a stable path | LocalSend starts at login and still does after an upgrade |
| Phoenix on a deleted Python | Change `phoenix_service.sh` so it requests uv-managed Python 3.12 explicitly, then re-run it from a current shell | The job runs on uv-managed 3.12 and Phoenix answers a request |
| Two Mac project venvs | Rebuild on mise or uv-managed Python | `pyvenv.cfg` has no Homebrew path |
| `com.email-mcp.fts` uses a uv cache path | Re-run the apple-mailbox-mcp installer from its uv tool Python | The job's program path is outside `~/.cache/uv` |
| personal-agent and entra-cache-refresh call or search Homebrew | Edit each source to use the shims folder, then reload the job | No Homebrew `uv` in either |
| VS Code Python selection on mise 3.14.5 | Select the mise Python shim, not another version folder | The selection survives a patch upgrade |

Reload each changed job and confirm its real operation, not only that it loaded.

### 4. Move `~/.dotfiles-agents` onto mise tools

This comes before any blanket update, so the services that call Homebrew `uv` and `node` are moved first.

**4.1 Prepare**

- Windows: ask the owner whether to commit the unfinished gate change from 18 December or drop it. Delete `catalog/local.toml.bak-hq` once they confirm it is a leftover. Copy `catalog/local.toml` to a private folder outside the repo. Stash the working changes including untracked files, record the stash id, fast-forward, restore, resolve any README conflict, and run the gate tests to confirm the restored work.
- Mac: for each `vendor/` repo with unpushed commits, ask whether to push them.
- Edits are made on one machine and reach the other only through a commit the owner approves. Until then the second machine keeps its own copy of the change.

**4.2 Point the catalog at mise**

- `catalog/paths.toml:9-10`: point `npx` and `uv` at the mise shims. Confirm how the file expands `~` and `${HOME}` first.
- `catalog/paths.toml:19` and `catalog/clients.toml:98`: put the mise shims folder first. Keep `/opt/homebrew/bin` last while `az` stays in Homebrew.
- `bin/agent-sync:7` and `bin/agent-update:6`: drop the Homebrew default and resolve `uv` from PATH.
- `AGENTS.md:151-229` and matching README text: replace the Homebrew guidance.
- Windows `catalog/local.toml`: repoint `node` at the mise shim.
- Confirm that a shim started by a GUI client or by launchd, with a working directory outside any project, still resolves `uv` and `npx` from the global mise config.
- Run the repo tests, then `make agent-check`. The dry run should change only command paths and PATH strings. Review any other difference it reports before syncing, because a sync also reconciles unrelated drift.
- `make sync` on the Mac, then `make serve-restart`.
- Check against the baseline: no `/opt/homebrew/bin/uv` or `npx` remains in the client configs or the three plists, the plists are still mode 0600, each served server answers an authenticated request and rejects an unauthenticated one, each client connects to the same servers, the `python-clean` hook fires, and the `vendor/` repos show no unexpected `uv.lock` changes.

**4.3 qmd and Entra**

- qmd: make it mise-owned on the Mac (drop the `os` filter in `common/mise/config.toml`), remove the npm global copy, and point the two `local.qmd.*` jobs at the shim. Put those two plists in a repo.
- Entra has four separate parts: the `vendor/entra-mcp` checkout, the editable uv tool install that provides `entra` and `entra-mcp` (with its extra `fastmcp` dependency), the MCP registration, and the daily refresh job. Give each one owner. The uv tool is declared in both the catalog and `~/.dotfiles/uv-tools.txt` today. Verify both commands after any change.

**4.4 Remove Homebrew uv and Node from the Mac**

- Only after 4.2, 4.3 and step 3 pass, and after checking `brew uses --installed` for both.
- Remove both from the Brewfile, delete the comment at `Brewfile:35`, uninstall them, and restart T3 Code and Claude desktop.
- Check: `uv`, `node` and `npx` each run from mise and report the locked version, and every baseline server and job still works.

### 5. Dotter proof of concept

Decides whether Dotter goes. Build it in a scratch copy, not in the live home directory.

What mise 2026.12.11 offers, from its help output and docs: `[dotfiles]` entries with modes `symlink`, `symlink-each`, `copy`, `template` (Tera) and `absent`, commands `mise dot diff`, `apply`, `status` and `unapply`, per-OS target variants, and `mise bootstrap` for packages, dotfiles, LaunchAgents and tools. The top-level commands are not marked experimental. Declared skills are.

What it could replace: Dotter and its pinned binary, `.dotter/`, the `preview` and `deploy` tasks, and possibly `Brewfile`, `windows/scoop.json` and parts of the platform scripts.

Work:

- Rewrite `.dotter/global.toml` (about 45 mappings in five packages) as `[dotfiles]` entries.
- Four files use `{{theme.x}}` substitutions: `common/claude/theme.json`, `common/ghostty/config`, `windows/powershell/conf.d/05-theme.ps1`, `windows/wezterm/wezterm.lua`. Convert them to Tera. `[vars]` holds scalars only, so load the palette file with `read_toml()`. `windows/powershell/profile.ps1` is only a forced copy.
- Windows: keep real symlinks (`dotfiles.windows_symlinks = true`). The mise config and lock tree must stay a single writable source in the repo, because `mise upgrade` writes the lock through those links. Copies would let the deployed lock drift from the repo while Git looks clean. SSH junction handling in `trust-links.ps1` stays wherever junctions remain.

Gate, all required:

- The expanded list of sources and targets matches Dotter's cache for each host (`.dotter/cache.toml`, `.dotter/cache-wsl.toml`), including file type and link target. An empty `mise dot diff` alone proves nothing, because a missing entry also produces an empty diff.
- Rendered templates match the files Dotter rendered.
- `apply` adopts the links Dotter already made without `--force`.
- A source edit, a new file in a mapped folder, a deleted source and a second `apply` all behave correctly.
- The host-specific Firefox mapping and the Linux, WSL and Linux desktop package split can be expressed.
- A mise upgrade writes the lock back into the repo, including a new versioned npm lock folder.

If any gate fails on something mise cannot express, keep Dotter and skip the Dotter part of step 9's gate.

If it passes: migrate, remove Dotter, and update the Goal section of this plan. For a fresh machine use `mise bootstrap --from <repo> --from-dir ~/.dotfiles`, because the default checkout location is under the mise data folder. Bootstrap starts LaunchAgents before it installs tools, so services that need mise tools must be started by a later phase.

### 6. Apply the ownership rule

First produce a disposition table with one row per installed tool on each machine: current owner, target owner, the mise identifier and backend where it moves, the executable it provides, and the command that proves it works. Tools mise cannot install are marked as such, with the reason. The owner reviews the table before anything moves.

Known inputs to that table:

- Windows candidates with a registry entry and a plausible Windows build: Nushell, PowerShell 7, bat, fd, ripgrep, fzf, eza, gh, lazygit, starship, bottom, fastfetch, cmake, zoxide, yazi, carapace, vivid, delta, jq, yq, just, typos, shellcheck, gitleaks, golangci-lint, d2, coreutils. None has been installed through mise on Windows yet. A registry entry does not prove a Windows build, so each is tried before its old copy goes.
- Not in the mise registry, so they stay with the platform manager: Git, zsh, WezTerm, Ghostty, gcc, Glance, fonts. Check komorebi, whkd, yasb and AeroSpace the same way and move any that mise can install.
- Mac: the Brewfile CLIs the registry lists, the 28 extra leaves per decision 3, the npm globals, cookiecutter and litellm (now under pipx), and azure-cli, which stays in Homebrew unless a mise install is proven with the servers that call `az`.
- Chocolatey keeps the VS 2019 Build Tools packages until Visual Studio 2022 is confirmed as the compiler in use.
- Give Git for Windows and Glance an owner or a README line.
- `wget2` does not provide `wget`. Check for callers before removing `wget`.

Then, per tool: install through mise, confirm the executable runs from the shim and reports the expected version, and only then remove the old copy.

- Moving Nushell and PowerShell 7 on Windows: install through mise, then repoint `windows/ssh/setup-sshd.ps1:6`, `windows/herdr/config.toml:25`, the WezTerm and Windows Terminal profiles and any scheduled task at the shim (`AppData\Local\mise\shims\nu.exe`, `pwsh.exe`). Re-run the sshd setup as administrator. Keep one SSH session open and log in from a second one, including through Moshi. Confirm the shim resolves when sshd starts it with no project folder and a service environment. Only then uninstall the Scoop Nushell and the standalone PowerShell 7. If a shim cannot serve as the sshd shell, sshd points at Windows PowerShell 5.1, which then starts Nushell from the shim.
- Moving tmux and Starship on the Mac follows the same order: install, repoint, test a fresh login and an SSH login, then remove the Homebrew copy.
- After moving Starship, zoxide, carapace or vivid: regenerate the shell init caches (`rld --regen` in Nushell, `rld -Regen` in PowerShell), confirm the generated files hold no Scoop path, and check the prompt renders in a fresh shell and over SSH.
- Measure fresh shell start and prompt render time before and after. Shims add a lookup on every call, and the prompt calls several tools.
- Mac: install mise standalone, remove it from the Brewfile and `README.md:50`. Clear the hiddenbar and vscodium receipts. Adopt Ghostty into Homebrew. Remove Homebrew pnpm and yarn, the uv tool `ruff`, `~/.local/bin/herdr` and the dangling `pip` link. Remove the SwiftBar and SketchyBar leftovers.
- Windows: remove standalone Obsidian 1.12.7 (check where its vault settings live first), the JetBrainsMono 3.3.0 installer, and rustup toolchains 1.92.0 and 1.100.1. Before removing 1.100.1, change `rust-toolchain.toml` in au05-companion to the current stable release and run its build and tests. Scan for other `rust-toolchain` files and overrides first. Herdr moves to mise.
- Change CLIs to `latest`. Keep lines for Python, Node and Go. The lock changes are committed only when asked.
- Check: every row of the disposition table has one owner, and each executable runs from its target owner.

### 7. Build the new `update`

One command, everything, no hold list. The three shell wrappers stay thin.

1. Take the lock folder first, so two runs cannot overlap, including two checks.
2. Check and show a summary per manager. The check may refresh package indexes and fetch Git state. It installs, upgrades and removes nothing.
3. Ask once. Declining leaves all installed software, links and lockfiles exactly as they were.
4. Apply in order: mise itself, mise tools, Rust, uv tools, the agents repo update, then Scoop or Homebrew.
5. Verify: doctor, a startup test of each shell (PowerShell profile, Nushell config, `zsh -lic`), `glance config:validate` on Windows, the autostart and service checks from steps 3 and 4.
6. Clean up old versions only after verification passes. Run `mise upgrade` with pruning turned off, because it prunes old versions on its own after a grace period. `mise self-update` also updates plugins unless told not to.
7. Exit nonzero on any failure and name the manager that failed.

Rollback: the mise lock is in Git, and Scoop keeps prior version folders until cleanup. Homebrew has no clean rollback, which is why step 6 shrinks it first.

Test cancellation and failure with stand-in manager commands that record what they were asked to do. The current `scripts/test-migration.sh` only reads dry-run task plans and cannot see what a platform script does.

### 8. Run the first full update on both machines

Run it, read the verify output, fix what falls out. Review the lock diff and test both machines. Commit when asked.

### 9. Replace the agents sync engine with mise

Target state: `~/.dotfiles-agents` holds a `mise.toml`, one data file describing the servers, a template per client, the skill sources, the instruction sources, the Python gate, the Git hooks and the Claude mods marketplace. The Python sync engine is gone.

Gate: step 5 must have shown that mise dotfiles holds up on both machines, whatever is decided about Dotter.

The engine is about 2,600 lines: `bin/agent_sync.py`, `bin/agentsync/`, `bin/agent_update.py`, `bin/agent_profile.py`, `bin/jsonc.py`. The gate (`bin/clean-python`, `bin/python_gate.py`, `bin/pygate/`, `githooks/`) is a separate tool and stays.

First change in this step: remove opencode. Delete its entry in `catalog/clients.toml`, `catalog/instructions/opencode-delegation.toml`, `catalog/plugins/python-clean.toml` and `python-clean.ts`, the opencode keys in the hook and server files, and the opencode text in `AGENTS.md`, the README and `docs/`. Run the engine tests and a dry-run sync afterwards. That leaves three clients to reproduce instead of four.

#### What was tested

Three throwaway prototypes on Windows with mise 2026.12.11, against scratch files only. Nothing was run on the Mac or against a real client config.

Run and observed:

- A `merge = true` entry deep-merged objects into JSON, JSONC and TOML targets and kept hand-made entries and other keys. It kept a comment in a JSONC file, which `agent-sync` refuses to write.
- `template = "tera"` works together with `merge`. `read_toml()` loaded one server table, and two templates rendered it into a Claude JSON fragment and a Codex TOML fragment, filtered by tag and using shim paths from `[vars]`. One definition per server can therefore be kept. Relative paths worked. `config_root` was empty in that context.
- Arrays are replaced, not appended. A merged hook array deleted a hand-made hook in it.
- Merge never removes. A server dropped from the source stayed in the target, and so would a single key dropped from inside a server that remains.
- A `block` entry wrote a marked block into a Markdown file. With `comment = "<!--"` the marker lines have no closing `-->`.
- `[skills.<name>]` with a `path:` source needed `experimental = true`. `mise skills sync --dir` linked skills into a named folder, and also linked mise's built-in `mise` skill.

Read from help or docs, not run: per-skill `dirs`, GitHub skill sources, `[bootstrap.repos]`, `[bootstrap.macos.launchd.agents]`, `npm:` tools as MCP launchers.

#### What the engine does today, and what replaces it

| Engine behaviour | Replacement | Open point |
|---|---|---|
| Renders each server into Claude Code, Claude Desktop and Codex | One `servers.toml` read by a template per client, applied as merge entries | The contract below must be reproduced |
| Replaces whole managed entries, removing stale keys, while keeping Codex `tools` approvals | Reconcile helper | Merge alone cannot do this |
| Tags, named excludes, client auto-detection, local overrides | Tag filtering in templates, values from the per-machine file | Auto-detection and arbitrary overrides have no direct equivalent |
| Rewrites served servers to `http` with an `Authorization` header for some clients | Template logic plus a secret source | How the token is supplied without printing it or committing it |
| Validates ports, collisions and the required token | A check task | Must exist before the engine is deleted |
| Writes the three LaunchAgents at mode 0600 and reloads them | `[bootstrap.macos.launchd.agents]` | Not tested. Mode, environment and reload behaviour to confirm on the Mac |
| Hooks, protecting hand-written groups | Merge entries that own each event array | Before overwriting, stop if the array holds an entry that is not ours |
| Instruction blocks | Block entries | Marker issue, and migrating existing blocks without leaving two |
| Skills, per client and per tag | `[skills]` with per-skill `dirs` | Existing links and real folders are left alone by `sync`, so ownership must be handed over explicitly |
| Skill packs, tracking added and removed skills | A GitHub `[skills]` source for the pack's folder, `mise skills upgrade` | Whether a folder source picks up skills added later |
| Claude Code plugins: options, ordering (`style` loads first), marketplace registration, uninstall | Merge entries plus a task | A merge keeps existing key order, so ordering needs the helper or a rewrite of the key |
| Vendor clones, pulls, build steps with retry, SSH URLs for identity | `[bootstrap.repos]` plus a build task | Not tested. Build retry marker and tag-pinned repos |
| Databricks: upstream tag discovery, dependency rewrite and `uv lock` | Its own task | Must be written |
| uv tool updates (apple-mailbox-mcp, entra-mcp) | `uv tool upgrade` in `update` | Ownership per step 4.3 |
| npm server version bumps | `npm:` tools in the global mise config, launched from shims | A project-level tool is invisible to a GUI client started elsewhere, so these belong in the global config |
| Re-sync after an update | The `update` task applies after upgrading | |
| Retirement list | Reconcile helper | |
| Unmanaged-items report | None | Dropped unless wanted |
| pi packages | None | Unused today |

Rendering contract to reproduce:

| Client | Behaviour |
|---|---|
| Claude Code | stdio or `http` types, and per-server extras such as Databricks `defer_loading` |
| Claude Desktop | Different config path per OS, an injected PATH on the Mac and none on Windows, stdio even for served servers |
| Codex | TOML tables, local servers only, existing tool approvals preserved |
| Windows | `cmd /c npx`, the uv shim, the notes vault path override |
| Mac | The `http` rewrite for selected clients, `Authorization` headers, LaunchAgent environment |

Environment references that the client resolves at launch must stay unresolved in the rendered output.

#### How to move it

The engine's entry point imports every module, the unmanaged report imports three of them, and the updater imports the skill pack code. Deleting modules one at a time would break the kinds not yet moved. So:

1. Build the mise side beside the engine, one kind at a time, with the engine untouched and still in use.
2. For each kind, prove equivalence on fixtures, not on live files: run the old renderer and the new one against the same empty, populated, drifted and partly removed inputs, and compare parsed values. Apply twice and require the second run to change nothing.
3. Cut a kind over by emptying it in the catalog, so the engine has nothing to do for it, and letting mise own it. The engine keeps running for the rest.
4. After every kind is cut over and both machines pass the baseline checks, delete the engine, its wrappers and its tests in one change. Move anything still needed out of `catalog/` first: skill folders, instruction sources, and the private local files.
5. Replace the `Makefile` with mise tasks and have `update` in `~/.dotfiles` call the agents update task. Then Scoop `make` can go.
6. Rewrite `AGENTS.md` and the README for the new layout.

Order of kinds: skills, skill packs, instruction blocks, MCP servers, hooks, Claude Code plugins, vendor repos, LaunchAgents, version updates including Databricks, retirement.

What is given up, knowingly: the unmanaged-items report, pi package management, client auto-detection, and automatic cleanup unless the reconcile helper covers it.

- Check after each kind: fixtures match, the live result matches the baseline in redacted form, a second apply changes nothing, and the servers, skills, hooks, plugin load order and jobs from the baseline still work on both machines. The gate tests still pass.

### 10. Fresh-machine gaps and README

- Rewrite the README around the ownership rule. It still describes Windows as WSL2-first, while native Nushell and PowerShell are primary.
- Windows prerequisites with exact commands, run from Windows PowerShell 5.1: Git, MSVC tools, Scoop, standalone mise. mise then installs PowerShell 7 and Nushell. Also the required user variables (`GITHUB_TOKEN`, `GITHUB_TOKEN_WORK`, `XDG_CONFIG_HOME`) and symlink permission.
- `.dotter/mitch-pc.toml` hardcodes a Firefox profile folder that is random per install.
- Mac: document the Keychain item names `.secrets.zsh` reads, put the AeroSpace watchdog in the repo or drop it, and resolve the seven taps outside the Brewfile.
- Verify a fresh setup on a clean account or machine, not on one that already works.

## Unrelated, do not mix in

The interrupted Beads task in `C:/Users/2015m/.t3/worktrees/duckyPad-Configurator/beads-workflow-checks` (issue dpc-zte) is separate. Its details are in the earlier T3 scratch handoff. Never run `bd reclaim`.
