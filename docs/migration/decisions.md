# Decisions

Part of the [migration plan](../migration-plan.md).

## Questions for the owner

Answer these and they move to the settled list below.

1. **Editor.** What replaces `nvim` as `EDITOR` and `VISUAL`? Recommended `code --wait`. Zed is the alternative on Windows. Blocks step 2.
2. **Mac Homebrew tools.** Confirm or change the three lists in [mac-homebrew.md](mac-homebrew.md). Blocks step 6.
3. **ghcup.** Do you still use Tidal for music? If yes, ghcup moves to mise. If no, ghcup and `~/.ghcup` go. Blocks step 6.
4. **Unfinished gate change.** The Windows copy of `~/.dotfiles-agents` holds uncommitted work from 18 December 2026 that makes the Python gate pass a project's `requires-python` to ruff (two new files, three edited). Commit it or drop it? Blocks step 4.
5. **`catalog/local.toml.bak-hq`.** A backup from 9 December in the same repo. Delete it? Blocks step 4.
6. **Unpushed Mac vendor commits.** `notes-mcp` (2), `sharepoint-mcp` (3) and `teams-mcp` (3) have commits that exist only on the Mac. Push them? Blocks step 4.
7. **ccusage.** Not in the mise registry. Try it through the npm backend, or remove it? Part of step 6.

## Settled

- mise-first ownership as written in the plan, with mise removed from Homebrew.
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
