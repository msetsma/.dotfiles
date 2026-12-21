# Migration plan: mise-first ownership and a safe blanket update

Written 21 December 2026. Revised after two independent reviews, one on Windows and one on the Mac. A new session starts here and follows the links.

It covers two repositories: `~/.dotfiles` (this one) and `~/.dotfiles-agents`. They stay separate.

## Goal

mise owns every tool it can install. Scoop and Homebrew own only what mise cannot. One `update` command brings everything current on both machines without breaking them. The Python sync engine in `~/.dotfiles-agents` is replaced by mise.

Configuration was deployed by Dotter. Step 5 replaced it with mise dotfiles.

## Supporting documents

- [Decisions](migration/decisions.md): everything the owner has settled.
- [Verified state](migration/state.md): what was checked on each machine.
- [Mac Homebrew tools](migration/mac-homebrew.md): keep, move or remove for every formula and cask outside the Brewfile.
- [Ownership checklist](migration/checklist.md): every tool on each machine, who owns it, and the gaps not yet covered.
- [Step 9 detail](migration/agents-engine.md): replacing the agents sync engine.

## Standing rules

- Both repos take commits straight to `main`. Follow each repo's `AGENTS.md`. Commit and push only when asked. No em or en dashes.
- Windows PC is `mitch-pc`. Mac is `APF1YN4YGV37`, reached through the linked T3 Code environment. Test Mac changes on the Mac.
- A move changes who owns a tool, never which machine has it. Do not install on one machine something that is only on the other. Do not state that something is installed without having checked it on that machine.
- Raycast stays installed on the Mac and out of the repo.
- A service that depends on a non-mise copy of a tool may break and be fixed later. Everything else that works today keeps working.
- Never print credentials. Compare secret-bearing files only in redacted form. Use synthetic values in prototypes.
- Never run two update checks at once. Scoop races on a Git ref.
- Refresh the state on the machine before each step. The state document is a snapshot.
- Ask before anything that cannot be undone: deleting application data, uninstalling an application that holds user state, pushing unpublished commits, deleting a folder that holds untracked or ignored files. Decisions already recorded as settled count as asked.
- Never discard the ignored `catalog/local.toml` in `~/.dotfiles-agents` or anything in its `vendor/` repos. A clean parent repo says nothing about ignored nested repos.

## Ownership rule

1. **mise first.** If mise can install it on that platform, mise owns it. That includes login shells and prompt tools.
2. **Prove it before falling back.** A missing registry entry is not proof. Try an explicit backend (`aqua:`, `github:`, `npm:`, `cargo:`) first. A tool goes to the platform manager only after a recorded platform limit or a failed install.
3. **Platform manager second.** Scoop or Homebrew owns what mise cannot install.
4. **Manual last.** Anything no manager can install gets one README line.
5. **One owner each.** A move is one change that does all of this: add the platform-scoped mise entry, update the lock, remove the entry from `windows/scoop.json` or the `Brewfile`, remove it from `scripts/platform.ps1` and `scripts/platform.sh`, verify, then uninstall the old copy. Afterwards run setup again and confirm it restores nothing.

Ownership is proven by the package receipt and the resolved executable, not by PATH alone. Cargo tools already resolve through the mise shims folder while Cargo still owns them.

mise itself is standalone and updates with `mise self-update`. Windows already is. The Mac moves in step 6.

Version policy: CLIs track `latest`. Python, Node and Go keep release lines. `update` announces when a new line exists.

Path policy: every breakage so far was a version-specific path saved somewhere that outlived the version. Long-lived things may reference only stable paths: the mise shims folder, Scoop `current`, and uv-managed Python minor-version folders.

Recovery: Windows PowerShell 5.1 and `cmd` on Windows, the system zsh on the Mac. Keep one open in a separate window during steps 2 and 6.

## Plan

Do the steps in order. Finish and verify each before the next. On steps that touch both machines, finish one machine before starting the other.

### 0. Baseline

Capture before changing anything, and keep it out of Git:

- Both repos on both machines: `git status` with untracked and ignored files, HEAD, and each `vendor/` repo's HEAD and distance from upstream.
- `mise ls`, `mise ls --missing`, and the dry-run output of `make agent-check`.
- The MCP servers each client connects to, the skills each client loads, the Claude plugin order, and whether the `python-clean` hook fires on a Python edit.
- Windows: Run keys, scheduled tasks, the shell each terminal launches and its resolved path, and where `bash` resolves from PowerShell, Nushell, Make, a Git hook and a Claude tool call.
- Mac: for each LaunchAgent in the state document, whether it is loaded and whether its service answers a real authenticated request.
- Two sets of copies of the client configs, the LaunchAgent plists and `catalog/local.toml`. One redacted, for comparing. One exact, made with `cp -p` into a folder only the owner can read, for rolling back. Never print the exact set.

### 1. Finish Windows pinning

- Rename the existing `~/.config/git/ignore` aside. It holds one Claude rule repeated 63 times, and the base file covers that rule. Delete it once the deploy succeeds.
- `mise run preview`. Expect the nine lock links and the Git ignore copy, nothing else. Then `mise run deploy`.
- `mise install`, then `mise ls --current`, `mise run doctor`, `mise run preview`.
- Remove go 1.27.5, python 3.15.0 and python 3.12.16. Keep python 3.13 and node 26.12.0, which projects pin. Leave Herdr for step 2.
- Run the extras task to refresh `UV_PYTHON_SEARCH_PATH`.
- Check: doctor passes, preview is empty, tracked files are unchanged, `mise ls --missing` is empty, fresh PowerShell and Nushell resolve python, go, node, rustc, uv and bd to mise at the locked version, and duckyPad-Configurator selects Python 3.13.

### 2. Removals

One commit per removal. Each removes the config, the manifest entries, the script lines and the installed copy together. Check after each: preview and doctor pass, setup run twice restores nothing, and a search for the name finds only these documents.

**Neovim.**

- Repo: `common/nvim`, its mapping in `.dotter/global.toml`, the `Brewfile` lines for neovim and tree-sitter-cli and the comment at line 33, the `scoop.json` entries (neovim, tree-sitter, luarocks, stylua, lua, lua51), the mise `lua` entry, `common/tmux/tmux.conf:227-228`, the Neovim helpers in `windows/wezterm/functions.lua` and `constants.lua`, `neovim` in `scripts/platform.sh` and `linux/install-tools.sh`, and `common/linters/stylua.toml` unless WezTerm's Lua still wants it.
- Editor becomes `code --wait` in `common/zsh/.zshenv`, `windows/nushell/autoload/00-env.nu`, `windows/nushell/config.nu` (`buffer_editor` may need a list) and `windows/powershell/conf.d/00-env.ps1`.
- Windows: uninstall the Scoop apps. Remove `~/.config/nvim`, `AppData\Local\nvim-data`, and the npm `neovim` module with its wrappers in `%APPDATA%\npm`.
- Mac: uninstall neovim, tree-sitter-cli, luajit, luv, unibilium, lpeg. Remove `~/.config/nvim`, `~/.local/share/nvim` (496 MB), `~/.local/state/nvim`, `~/.cache/nvim`. The root-owned `/usr/local/bin/neovim-node-host` waits for step 4.4.

**Herdr.** The owner confirmed the two sessions inside the Mac's Herdr server are stale.

- Repo: the `herdr` entry in `common/mise/config.toml` and the lock, `common/herdr/`, `windows/herdr/`, their mappings, the Herdr line in `common/glance/widgets/releases.yml`, the comment in `macos/ghostty/platform`.
- Windows: every mise Herdr version, the standalone release in `~/.herdr`, the `Programs\Herdr` junction, `herdr-app`, `herdr-core`, its config and session data, and its PATH entry.
- Mac: stop the Herdr server, then remove the mise install, `~/.local/bin/herdr` and `~/.config/herdr` (sessions, sockets, logs).
- Keep the Herdr entries in the agents `catalog/retired.toml` until its hooks are confirmed gone.

**tmux.** Not used on any machine.

- Repo: `common/tmux/`, its mapping, the `Brewfile` line, `common/zsh/integrations/tmux/`, the tmux branches in `common/zsh` (`.zshrc`, `keybindings.zsh`, the `rld` and `work-tree` functions, the `clip-widget` and `zle-helper-widget` widgets), the tmux branches in `windows/nushell/autoload/30-worktree.nu` and `windows/powershell/conf.d/40-worktree.ps1`, and `tmux` in `scripts/platform.sh` and `linux/install-tools.sh`. Read each branch first. The worktree commands must still work without tmux.
- Mac: uninstall tmux after confirming no tmux server is running, and remove `~/.tmux.conf`.

**zoxide** (Windows).

- Repo: the `scoop.json` entry, its init in `windows/nushell/env.nu` and `windows/powershell/conf.d/10-init.ps1`, its keybinds in `windows/nushell/autoload/60-keybinds.nu` and `windows/powershell/conf.d/70-keybinds.ps1`, and its name in the `rld` regeneration lists.
- Machine: uninstall it and delete its cached init files.

**Nushell** (Windows). PowerShell 7 becomes the only shell.

- Repo: `windows/nushell/`, its mapping, the `scoop.json` entry, the default shell and launch menu in `windows/wezterm` (switch to `pwsh`), and the Nushell notes in `AGENTS.md` and the README.
- Machine: uninstall it, remove `~/.config/nushell` and `%APPDATA%\nushell`.
- Check: WezTerm opens PowerShell 7 with the profile loaded.

**Small removals.** Windows: yazi, AutoHotkey, graphviz, sccache, claude-agent-acp (mise), the uv tool entra-mcp and its line in `uv-tools.txt` for Windows, the npm wrappers and modules in `%APPDATA%\npm`, the VS 2019 build tools and then Chocolatey. Check what starts AutoHotkey first (`windows/startup`, komorebi, whkd). Mac: cloudflared, imagemagick, ghostscript, gh-insights, and the `local.aerospace-watch` job with its script in `~/.cache`.

**Moshi and the SSH server** (Windows).

- Repo: the README section and diagram, `docs/ssh-mosh-setup-guide.md`, `common/zsh/functions/public/moshi`, the `MOSHI_CLIENT` lines in `common/tmux/tmux.conf`, all of `windows/ssh/`, the sshd comment in `.dotter/global.toml`.
- Machine: the `MoshiHook` Run entry, its install folders, config and PATH entry, and any hook it added to Claude. Remove the OpenSSH server capability, not only the service. Remove both firewall rules, "OpenSSH SSH Server (sshd)" and "Windows SSH (Moshi)". Delete `HKLM\SOFTWARE\OpenSSH\DefaultShell`. Remove the Moshi key from `administrators_authorized_keys`. On the Mac, remove the empty `~/.config/moshi`.
- Keep the SSH client, `ssh-agent` and the keys. Both dotfiles repos and the vendor repos use `git@github.com`.
- Check: `git fetch` works in `~/.dotfiles` over SSH.

**WSL2** (Windows). Native Linux stays a supported target, so `linux/` and the `linux` and `linux-desktop` packages stay.

- First confirm `bash` resolves to Git Bash in every context from the baseline. The agents `Makefile` calls bare `bash`, and `C:\WINDOWS\system32\bash.exe` is the WSL launcher. Fix the PATH order before going on if any context finds the launcher first.
- Repo: `windows/wsl/.hushlogin` and `wsl.conf`, `.dotter/mitch-wsl.toml`, the WSL branches in `common/zsh` (`platform.zsh`, `adapters.zsh`, `aliases.zsh`, `.zshrc`, the `cmds`, `gimmie` and `repo` functions, `tests/test-repo.zsh`), the `/proc/version` check in `scripts/platform.sh`, the WSL tasks in `mise.toml`, the WSL domain in `windows/wezterm`, the WSL notes in `linux/`. Read each zsh branch first, because the Mac and Linux share those files.
- Keep `windows/wsl/.wslconfig`. It sets global WSL behaviour, and Docker Desktop's distro still runs on WSL2.
- Machine: unregister the `Ubuntu` distro only. Remove its Windows Terminal profile, the VS Code WSL host setting and `.dotter/cache-wsl.toml`. Leave the WSL feature on and `docker-desktop` alone.
- Check: Docker runs a container, and `make agent-check` runs in the agents repo.

**opencode leftovers in this repo.** `common/zsh/.zshrc:170-171` and the comment in `common/zsh/.secrets.zsh:12`. The agents repo part is in step 9.

**Docs.** Rewrite the README layout and architecture diagram for native Windows, the Mac and native Linux. Remove the WSL, Moshi, SSH and Herdr gotchas from `AGENTS.md`. Trim `.gitignore` to the macOS files, the Dotter local and cache files, `.claude/`, `.agents/`, `.codex/`, the zsh completion dumps, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/` and `mise.local.toml`. Confirm `git status --ignored` lists the same files before and after.

### 3. Fix the saved-path breakages

First, on both machines, make uv record a Python path that survives a patch upgrade. `python-preference` stays `system`, so mise remains the one owner of Python. `UV_PYTHON_SEARCH_PATH` lists only mise's minor-version links (`installs/python/3.14`), newest first, and never the shims folder, because through a shim uv records the patch-version folder. Windows sets it in the `extras` task, macOS and Linux in `common/zsh/.zshenv`.

| Problem | Fix | Check |
|---|---|---|
| T3 Code and Claude desktop cache a PATH with mise install folders (Mac) | In `.zshrc`, run `mise activate zsh` only when stdin is a terminal, else use shims. Delete `~/.t3/userdata/shell-environment-cache.json`. Restart both apps | A new agent session's PATH has the shims folder and no `installs/` folder |
| The same on Windows: old PowerShell, Herdr, Moshi, Node, Volta and pnpm paths in the T3 cache | Find the source of each entry in the user PATH and remove the dead ones. Delete the cache. Restart | Same check |
| LocalSend autostart points at a version folder (Windows) | Install through mise first and confirm it starts with its settings, which Scoop keeps in its own persist folder. Move the Run entry, with its hidden-launch argument, to a stable path. Then remove the Scoop copy and its manifest entry | Starts at login, and still does after an upgrade |
| Phoenix runs on a deleted Python (Mac) | In `phoenix_service.sh`, use the shims `uvx` by full path, not `command -v`, and request managed Python 3.12 | The job runs on a uv-managed folder and Phoenix answers a request |
| `com.email-mcp.fts` froze its installer's PATH (Mac) | Re-run the installer with a PATH of only the shims and system folders | The plist holds no `installs/` or `.opencode` path |
| personal-agent calls Homebrew `uv` (Mac) | Point its source at the shims folder and reload | No Homebrew `uv` in the job |
| VS Code Python selection on mise 3.14.5 (Mac) | Select the mise Python shim | Survives a patch upgrade |

`entra-cache-refresh` needs `az` on its PATH, so `/opt/homebrew/bin` stays there while azure-cli is in Homebrew. The broken project venvs on the Mac are left alone. The owner will rebuild any that are needed.

Reload each changed job and confirm its real operation, not only that it loaded.

### 4. Move `~/.dotfiles-agents` onto mise tools

This comes before any blanket update, so the services that call Homebrew `uv` and `node` move first.

**4.1 Prepare.** Pull on both machines so both sit on the same commit. On the Mac, push the unpushed commits in `vendor/notes-mcp`, `vendor/sharepoint-mcp` and `vendor/teams-mcp` to `origin main`. If either machine has local changes, stash them, note the id of the stash that command created, and restore that exact stash.

**4.2 Point the catalog at mise.**

- `catalog/paths.toml:9-10`: point `npx` and `uv` at the mise shims. Confirm how the file expands `~` first.
- `catalog/paths.toml:19` and `catalog/clients.toml:98`: mise shims folder first. Keep `/opt/homebrew/bin` last while `az` stays in Homebrew.
- `bin/agent-sync:7` and `bin/agent-update:6`: resolve `uv` from PATH.
- `bin/agentsync/common.py:226-233` logs whole pending entries, tokens included, when a sync meets commented JSON. Redact it before any live sync.
- `AGENTS.md` and README: replace the Homebrew guidance.
- Windows `catalog/local.toml`: repoint `node` at the mise shim, then run and verify a Windows sync.
- Confirm a shim started by a GUI client or launchd, outside any project, still resolves `uv` and `npx` from the global mise config.
- Run the repo tests, then `make agent-check`. The dry run should change only command paths and PATH strings. Review anything else before syncing.
- `make sync` on the Mac, then `make serve-restart`.
- Check against the baseline: no Homebrew `uv` or `npx` in the client configs or plists, plists still mode 0600, each served server answers an authenticated request and rejects an unauthenticated one, each client connects to the same servers, the hook fires, the `vendor/` repos show no unexpected `uv.lock` changes. The databricks server must answer in both Claude clients, because it spawns the `databricks` CLI from PATH.
- Way back: restore the exact copies from step 0 and reload.

**4.3 qmd and Entra.**

- qmd on the Mac: set its mise entry to `os = ["windows", "macos"]`, remove the npm global copy, point the two `local.qmd.*` jobs at the shim, and put those plists in a repo.
- Entra on the Mac has four parts: the `vendor/entra-mcp` checkout, the editable uv tool that provides `entra` and `entra-mcp`, the MCP registration and the daily refresh job. Give each one owner and verify both commands.
- Entra is not wanted on Windows. Its uv tool is removed in step 2.

**4.4 Remove Homebrew uv and Node from the Mac.**

- Only after 4.2, 4.3 and step 3 pass. `brew uses --installed` is empty for both today. Recheck.
- Remove both from the `Brewfile`, uninstall them, and restart T3 Code and Claude desktop.
- With sudo, remove the root-owned leftovers in `/usr/local`: `bin/npm`, `bin/npx`, `bin/corepack`, `bin/neovim-node-host`, `bin/pip` and the three modules under `lib/node_modules`.
- Check: `uv`, `node` and `npx` run from mise at the locked version, and every baseline server and job still works.

### 5. Dotter proof of concept

Build it in a scratch copy, not the live home directory.

Status: migrated. The owner approved it with the Linux run still open. The repo and the Windows PC use mise `[dotfiles]` since 2026-12-21 and Dotter is gone from both. The Mac keeps Dotter's links until the Mac steps in [migration/dotter-poc.md](migration/dotter-poc.md) are run. Linux is untested.

What mise offers, from its help and docs: `[dotfiles]` entries with modes `symlink`, `symlink-each`, `copy`, `template` (Tera) and `absent`, the commands `mise dot diff`, `apply`, `status` and `unapply`, per-OS variants, and `mise bootstrap`.

Work:

- Rewrite the mappings left in `.dotter/global.toml` after step 2 as `[dotfiles]` entries.
- Convert the four files that use `{{theme.x}}` to Tera, loading the palette with `read_toml()`.
- Windows keeps real symlinks. The mise config and lock tree must stay one writable source in the repo, because `mise upgrade` writes the lock through those links.

Gate, all required:

- The expanded list of sources and targets matches Dotter's cache on each active machine, and a native Linux fixture, including file type and link target. An empty `mise dot diff` alone proves nothing.
- Rendered templates match what Dotter rendered.
- `apply` adopts the links Dotter already made without `--force`, and a failed adoption can be undone with Dotter still installed.
- A source edit, a new file in a mapped folder, a deleted source and a second `apply` all behave correctly.
- The host-specific Firefox mapping and the `linux` and `linux-desktop` split can be expressed.
- A mise upgrade writes the lock back into the repo, including a new versioned npm lock folder. Test this with Dotter too. Windows deploys single files today, so a new folder can escape the tracked tree.

If it passes: migrate, remove Dotter, keep the `preview`, `deploy` and `doctor` task names or update every caller, including `rld`. If it fails: keep Dotter. Step 9 does not depend on this result. It runs its own feature tests.

### 6. Apply the ownership rule

First close the gaps in the [ownership checklist](migration/checklist.md): give every item in its two gap tables an owner or a removal, and walk the installed programs that were never checked. The owner reviews the checklist before anything moves. Record the mise backend for each move as it is proven.

Then move one tool at a time, per rule 5.

**Windows shells.** The repo's own tasks need `pwsh`, so order matters.

1. From Windows PowerShell 5.1, confirm standalone mise runs with no PowerShell 7 on PATH.
2. Install PowerShell 7 through mise.
3. Repoint everything that launches a shell at the shims: `windows/wezterm/functions.lua:32` and the launch menu in `wezterm.lua`, the Windows Terminal profiles, and the user PATH order so the shim wins. WezTerm already launches `pwsh` after step 2.
4. Restart T3 Code and Claude Code. Confirm a new T3 terminal, a new agent command and a Claude hook each run the mise `pwsh`.
5. Run `mise run preview` and `mise run doctor` from the mise `pwsh`.
6. Only then uninstall standalone PowerShell 7. Recheck step 4.

Way back: reinstall PowerShell 7 from PowerShell 5.1 with its original installer.

**Additions the owner asked for.** Windows: lazydocker and git-lfs through mise, Hack Nerd Font through Scoop, plain Fira Code into the manifest. Mac: shellcheck, golangci-lint and coreutils through mise. Scope each mise entry to its machine with `os`.

**Shadowing.** After each mise install, compare the shims folder before and after. A package that ships many single commands must not shadow system ones. `aqua:uutils/coreutils` does (about 100 shims such as `ls`, `date`, `sort`), so coreutils uses the `cargo:` backend, which builds one multi-call binary.

**Prompt tools.** After moving Starship, carapace or vivid, regenerate the init caches (`rld -Regen`), confirm they hold no Scoop or version-folder path, and check the prompt in a fresh shell. On the Mac, check what path Starship writes into the prompt when it runs through a shim. Measure shell start time before and after.

**mise on the Mac.** All 57 shims are links to `/opt/homebrew/bin/mise`. Install standalone mise, run `mise reshim --force`, and confirm with `readlink` that the shims point at the new binary. Re-run the service checks. Only then remove mise from the `Brewfile`, `README.md` and Homebrew. Way back: `brew install mise` and reshim.

**Mac cleanup.**

- Before removing gopass, confirm nothing else needs `gpg`, for example Git commit signing. gnupg leaves with gopass.
- Remove pipx with cookiecutter and litellm.
- Declare every uv tool in `uv-tools.txt` per machine. Today it lists only `entra-mcp`.
- coreutils on the Mac comes from mise. Remove the Cargo install of it from `scripts/platform.sh`.
- Clear the hiddenbar and vscodium receipts. Adopt Ghostty into Homebrew. Remove Homebrew pnpm and yarn, the uv tool `ruff`, the SwiftBar and SketchyBar leftovers, and the dead `~/.zprofile` and `~/.zshrc` in the home folder.
- Remove `core.excludesfile` from `~/.gitconfig` and the old `~/.gitignore_global`, or Git never reads the deployed base ignore.
- azure-cli stays in Homebrew with its `python@3.13`.

**Windows cleanup.** Remove gcc and cmake. Remove standalone Obsidian after checking where its vault settings live, and the old JetBrainsMono installer. Set au05-companion's `rust-toolchain.toml` to `stable`, run its build and tests, then remove rustup toolchains 1.92.0 and 1.100.1. Chocolatey keeps the VS 2019 Build Tools until Visual Studio 2022 is confirmed as the compiler in use. `wget2` does not provide `wget`, so check for callers before removing either.

Finally change CLIs to `latest`, keeping lines for Python, Node and Go.

Check: every row of the checklist is ticked, each tool has one owner by receipt, and a second setup run installs nothing.

### 7. Build the new `update`

One command, everything, no hold list.

- One orchestrator holds one lock from check through cleanup. The three shell wrappers call it once. They no longer make separate check and update calls. A direct check uses the same lock. A stale lock from a dead process is detected and cleared.
- Check shows a summary per manager. It may refresh indexes and fetch Git state. It installs, upgrades and removes nothing.
- Ask once. Declining leaves software, links and lockfiles exactly as they were.
- Before applying, copy the lock tree and config as they are on disk, including uncommitted changes.
- Apply in order: mise itself, mise tools, Rust, Cargo tools, uv tools, the agents repo update, then Scoop or Homebrew. Turn off each manager's own cleanup while applying.
- Verify: doctor, a startup test of each shell, `glance config:validate` on Windows, and the autostart and service checks from steps 3 and 4.
- Clean up old versions only after verification passes, and never a version a project pins.
- Exit nonzero on any failure and name the manager that failed.

Before this step, fix the agents updater. `bin/agent_update.py` reports success when an npm lookup or Git inspection fails (lines 433, 461-462, 759-762) and ignores the exit code of its uv check (138-146).

Test with stand-in manager commands that record what they were asked to do: a failed lookup, an interrupted run, two competing checks, a declined prompt, a failure partway through applying, and a failed verification.

Rollback: the saved lock tree for mise, Scoop's prior version folders. Homebrew has no clean rollback, which is why step 6 shrinks it first.

### 8. Run the first full update

One machine, through verification, then the other. Review the lock diff, since both machines write the same lock tree. Commit when asked.

### 9. Replace the agents sync engine with mise

Remove opencode, add a per-kind switch to the old engine, build the mise version beside it, prove each kind on fixtures, cut over one kind at a time, then delete the engine in one change. Detail in [migration/agents-engine.md](migration/agents-engine.md).

### 10. Fresh-machine gaps and README

- Rewrite the README around the ownership rule.
- Windows prerequisites with exact commands, run from Windows PowerShell 5.1: Git, MSVC tools, Scoop, standalone mise, the user variables (`GITHUB_TOKEN`, `GITHUB_TOKEN_WORK`, `XDG_CONFIG_HOME`) and symlink permission. mise then installs PowerShell 7.
- `.dotter/mitch-pc.toml` hardcodes a Firefox profile folder that is random per install.
- Mac: document the Keychain item names `.secrets.zsh` reads, put the AeroSpace watchdog in the repo or drop it, resolve the taps outside the Brewfile, and decide whether the Mac Glance mappings stay with no Glance binary.
- Run the full bootstrap twice on a clean Windows account, a clean Mac account and a native Linux fixture.
