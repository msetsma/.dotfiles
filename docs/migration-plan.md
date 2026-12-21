# Migration plan: mise-first ownership and a safe blanket update

Written 21 December 2026. This is the working document for the migration. A new session starts here and follows the links.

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
- Refresh the state before each step. [migration/state.md](migration/state.md) is a snapshot and has already drifted once.
- Ask before anything that cannot be undone: deleting application data, uninstalling an application that holds user state, pushing unpublished commits, deleting a directory that holds untracked or ignored files.
- Do not discard the uncommitted and untracked work in the Windows copy of `~/.dotfiles-agents`, its ignored `catalog/local.toml`, or the unpushed commits in the Mac `vendor/` repos. A clean parent repo says nothing about ignored nested repos.

## Ownership rule

1. **mise first.** If mise can install it on that platform, mise owns it.
2. **Platform manager second.** Scoop or Homebrew owns what mise cannot install: GUI apps, fonts, system libraries.
3. **No exception for login infrastructure.** Nushell, PowerShell 7, Starship, tmux and the other shell tools move to mise like everything else. What makes that safe is a recovery shell that mise cannot break: Windows PowerShell 5.1 and `cmd` on Windows, the system zsh on the Mac. Everything that launches a shell (WezTerm, Windows Terminal, scheduled tasks) is repointed at the mise shim before the old copy is removed. The only things left outside mise are those it cannot install: Git and zsh (not in the registry), terminals, window managers, GUI apps, fonts and compilers.
4. **Manual last.** Anything no manager can install gets one README line saying how to install and update it.
5. **One owner each.** When a tool moves, remove the old copy in the same step, after checking the mise copy resolves and runs.

mise itself is standalone and updates with `mise self-update`. Windows already is (`~/.local/bin/mise.exe`). The Mac gets mise from Homebrew today and moves in step 6.

Version policy: CLIs track `latest`. Python, Node and Go keep release lines, because crossing a line invalidates virtual environments. `update` announces when a new line exists.

Path policy: every breakage found so far was a version-specific path saved somewhere that outlived the version. Long-lived things may reference only stable paths: mise shims first (they are real `.exe` files on Windows), Scoop `current` for what stays in Scoop, uv-managed Python.

## Supporting documents

- [Decisions](migration/decisions.md): what is settled and the questions still waiting on the owner.
- [Verified state](migration/state.md): what was checked on each machine on 21 December 2026.
- [Mac Homebrew tools](migration/mac-homebrew.md): keep, move or remove for the 28 tools outside the Brewfile.
- [Expected inventory](migration/inventory.md): what each machine should hold when the run is finished, as a checklist.
- [Step 9 detail](migration/agents-engine.md): replacing the agents sync engine.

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

- Delete the existing `~/.config/git/ignore` on Windows. It holds one Claude settings rule repeated about sixty times, appended by a tool, and the base file in `common/git/ignore` covers that rule. Check the Mac for the same file before deploying there.
- `mise run preview`, confirm only the nine lock links and the Git ignore copy, then `mise run deploy`.
- `mise install`, then `mise ls --current`, `mise run doctor`, `mise run preview`.
- Remove go 1.27.5, python 3.15.0, python 3.12.16 and every herdr version. Keep python 3.13 and node 26.12.0, which projects pin.
- Run the extras task to refresh `UV_PYTHON_SEARCH_PATH`.
- Check: doctor passes, preview is empty, tracked files are unchanged, fresh PowerShell and Nushell resolve python, go, node, rustc, uv and bd to mise and each reports the locked version, and duckyPad-Configurator selects Python 3.13.

### 2. Scrap Neovim, WSL2 and Moshi

Three removals, one commit each. Neovim first.

**WSL2** (no longer used). In the repo: `windows/wsl/`, `.dotter/mitch-wsl.toml`, the WSL package and mappings in `.dotter/global.toml`, the WSL branches in `common/zsh` (`platform.zsh`, `adapters.zsh`, `aliases.zsh`, `.zshrc`, the `cmds`, `gimmie` and `repo` functions and `tests/test-repo.zsh`), the `/proc/version` check in `scripts/platform.sh`, WSL tasks in `mise.toml`, the WSL domain in `windows/wezterm/wezterm.lua` and `functions.lua`, and the WSL notes in `linux/README.md` and `linux/install-tools.sh`. On the machine: the ignored `.dotter/cache-wsl.toml`. On the machine also: unregister the `Ubuntu` distro, which the owner confirmed holds nothing to keep. Leave the WSL feature on and leave the `docker-desktop` distro alone, because Docker Desktop is installed and runs on WSL2. Native Linux stays a supported target, so keep `linux/`, the `linux` and `linux-desktop` Dotter packages and the Linux branches. Only the WSL-specific parts go. Read each zsh branch before deleting it, because the Mac and native Linux share those files.

**Moshi** (no longer used). In the repo: the README section and its diagram, `docs/ssh-mosh-setup-guide.md`, `common/zsh/functions/public/moshi`, the `MOSHI_CLIENT` lines in `common/tmux/tmux.conf` (86-87, 113-114), and the Moshi parts of `windows/ssh/setup-sshd.ps1`. On Windows: the `moshi-hook` service and any hook it added to Claude, the Moshi key in `administrators_authorized_keys`, and the "Windows SSH (Moshi)" firewall rule. 

**The SSH server and Herdr** (no longer needed). Only the server goes. Stop and disable the `sshd` service, remove `windows/ssh/` (both scripts) and the firewall rule. Keep the SSH client, `ssh-agent` and the keys, because every Git remote on this PC uses `git@github.com`. Remove Herdr on both machines: the `herdr` entry in `common/mise/config.toml` and the lock, `common/herdr/`, `windows/herdr/`, their Dotter mappings, the standalone copies in `~/.herdr` on Windows and `~/.local/bin/herdr` on the Mac, and any Herdr folder on PATH. The SSH login checks in steps 1 and 6 no longer apply.

**Docs.** Rewrite the README layout section and its architecture diagram for native Windows, the Mac and native Linux only. Drop the WSL and Moshi gotchas from `AGENTS.md`, and the SSH one if sshd goes.

**Neovim.**

- Repo: delete `common/nvim`, the mapping at `.dotter/global.toml:6`, `Brewfile:22-23`, the `scoop.json` entries (neovim, tree-sitter, luarocks, stylua, lua, lua51), the mise `lua` entry, `common/tmux/tmux.conf:227-228`, the entry at `windows/ssh/trust-links.ps1:12`, the Neovim helpers at `windows/wezterm/functions.lua:5-6` and `windows/wezterm/constants.lua:46`, and `neovim` in `scripts/platform.sh:21` and `linux/install-tools.sh`. Update the `AGENTS.md` and `README.md` mentions.
- Set the editor to `code --wait` in `common/zsh/.zshenv:1-2`, `windows/nushell/autoload/00-env.nu:6-7`, `windows/nushell/config.nu:7` (`buffer_editor`, which may need a list form for a command with arguments) and `windows/powershell/conf.d/00-env.ps1:4-5`.
- Keep Scoop `make`. Step 9 still needs it.
- Trim `.gitignore`. It is a generic template. Keep the macOS files, `.dotter/local.toml` and the Dotter caches (until Dotter goes), `.claude/`, `.agents/`, `.codex/`, the zsh completion dumps and `__pycache__/`. Add `mise.local.toml`, `.pytest_cache/` and `.ruff_cache/`. Drop the WezTerm, Starship, IDE, Node, virtualenv, `dist/`, `build/`, `target/`, Databricks and backup-file rules. The `wezterm-*.*` line carries an inline comment, which Git does not support, so it never matched anything. Check before and after that `git status --ignored` lists the same files.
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

- Windows: commit or drop the unfinished gate change from 18 December, per question 1 in the decisions. Delete `catalog/local.toml.bak-hq`. Copy `catalog/local.toml` to a private folder outside the repo. Stash the working changes including untracked files, record the stash id, fast-forward, restore, resolve any README conflict, and run the gate tests to confirm the restored work.
- Mac: push the unpushed commits in `vendor/notes-mcp`, `vendor/sharepoint-mcp` and `vendor/teams-mcp`. Confirm each remote and branch first.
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
- Windows: keep real symlinks (`dotfiles.windows_symlinks = true`). The mise config and lock tree must stay a single writable source in the repo, because `mise upgrade` writes the lock through those links. Copies would let the deployed lock drift from the repo while Git looks clean.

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

- Windows candidates with a registry entry and a plausible Windows build: Nushell, PowerShell 7, bat, fd, ripgrep, fzf, eza, gh, lazygit, starship, bottom, fastfetch, cmake, zoxide, yazi, carapace, vivid, just, typos, shellcheck, gitleaks, golangci-lint, d2, coreutils. None has been installed through mise on Windows yet. A registry entry does not prove a Windows build, so each is tried before its old copy goes.
- Not in the mise registry, so they stay with the platform manager: Git, zsh, WezTerm, Ghostty, gcc, Glance, fonts. Check komorebi, whkd, yasb and AeroSpace the same way and move any that mise can install.
- Mac: the Brewfile CLIs the registry lists, the extra leaves per [migration/mac-homebrew.md](migration/mac-homebrew.md), the npm globals, cookiecutter and litellm (now under pipx), and azure-cli, which stays in Homebrew unless a mise install is proven with the servers that call `az`.
- Chocolatey keeps the VS 2019 Build Tools packages until Visual Studio 2022 is confirmed as the compiler in use.
- Give Git for Windows and Glance an owner or a README line.
- `wget2` does not provide `wget`. Check for callers before removing `wget`.

Then, per tool: install through mise, confirm the executable runs from the shim and reports the expected version, and only then remove the old copy.

- Moving Nushell and PowerShell 7 on Windows: install through mise, then repoint the WezTerm and Windows Terminal profiles and any scheduled task at the shim (`AppData\Local\mise\shims\nu.exe`, `pwsh.exe`). Open a fresh terminal and confirm both shells start and load their config. Only then uninstall the Scoop Nushell and the standalone PowerShell 7.
- Moving tmux and Starship on the Mac follows the same order: install, repoint, test a fresh login, then remove the Homebrew copy.
- After moving Starship, zoxide, carapace or vivid: regenerate the shell init caches (`rld --regen` in Nushell, `rld -Regen` in PowerShell), confirm the generated files hold no Scoop path, and check the prompt renders in a fresh shell.
- Measure fresh shell start and prompt render time before and after. Shims add a lookup on every call, and the prompt calls several tools.
- Mac: install mise standalone, remove it from the Brewfile and `README.md:50`. Clear the hiddenbar and vscodium receipts. Adopt Ghostty into Homebrew. Remove Homebrew pnpm and yarn, the uv tool `ruff`, `~/.local/bin/herdr` and the dangling `pip` link. Remove the SwiftBar and SketchyBar leftovers.
- Windows: remove standalone Obsidian 1.12.7 (check where its vault settings live first), the JetBrainsMono 3.3.0 installer, and rustup toolchains 1.92.0 and 1.100.1. Before removing 1.100.1, change `rust-toolchain.toml` in au05-companion to the current stable release and run its build and tests. Scan for other `rust-toolchain` files and overrides first. Herdr is removed in step 2.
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

Build the mise version beside the Python engine, prove each kind on fixtures, cut over one kind at a time, then delete the engine in one change. Remove opencode first. Full detail in [migration/agents-engine.md](migration/agents-engine.md).

### 10. Fresh-machine gaps and README

- Rewrite the README around the ownership rule. It still describes Windows as WSL2-first, while native Nushell and PowerShell are primary.
- Windows prerequisites with exact commands, run from Windows PowerShell 5.1: Git, MSVC tools, Scoop, standalone mise. mise then installs PowerShell 7 and Nushell. Also the required user variables (`GITHUB_TOKEN`, `GITHUB_TOKEN_WORK`, `XDG_CONFIG_HOME`) and symlink permission.
- `.dotter/mitch-pc.toml` hardcodes a Firefox profile folder that is random per install.
- Mac: document the Keychain item names `.secrets.zsh` reads, put the AeroSpace watchdog in the repo or drop it, and resolve the seven taps outside the Brewfile.
- Verify a fresh setup on a clean account or machine, not on one that already works.

## Unrelated, do not mix in

The interrupted Beads task in `C:/Users/2015m/.t3/worktrees/duckyPad-Configurator/beads-workflow-checks` (issue dpc-zte) is separate. Its details are in the earlier T3 scratch handoff. Never run `bd reclaim`.
