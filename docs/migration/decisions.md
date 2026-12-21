# Decisions

Part of the [migration plan](../migration-plan.md).

## Questions for the owner

1. **Native Linux.** `linux/` targets a Surface Pro 7 running GNOME. Is that machine still in use? If not, `linux/`, the Linux Dotter packages and the Linux branches go in step 2 with WSL2.
2. **The WSL distro.** Unregistering it deletes every file inside it. Is there anything in it to keep, or can it be unregistered and the WSL feature turned off?
3. **SSH into the PC and Herdr.** Moshi was the reason for Windows sshd, `trust-links.ps1` and the Herdr setup. With Moshi gone, does anything else connect to the PC over SSH, and do you still use Herdr on either machine? If not, sshd is disabled and Herdr is removed in step 2.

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
- The editor is `code --wait` on both machines.
- The Mac Homebrew lists in [mac-homebrew.md](mac-homebrew.md) are confirmed. ccusage and ghcup are removed, with `~/.ghcup`. Tidal is not used.
- `catalog/local.toml.bak-hq` in the Windows copy of `~/.dotfiles-agents` is deleted in step 4.
- The eight unpushed commits in the Mac `vendor/` repos (`notes-mcp`, `sharepoint-mcp`, `teams-mcp`) are pushed in step 4.
- `.gitignore` is trimmed in step 2 to what this repo can produce.
- The unfinished gate change from 18 December is committed in `~/.dotfiles-agents`.
- This repo takes commits straight to `main`. No PR for the plan.
- WSL2 and Moshi are no longer used and are scrapped in step 2.
