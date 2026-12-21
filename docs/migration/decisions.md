# Decisions

Part of the [migration plan](../migration-plan.md).

## Questions for the owner

1. **Mac casks.** Confirm the recommendation in [mac-homebrew.md](mac-homebrew.md): keep bitwarden, obsidian, imcp, capso and git-credential-manager, remove kap, github, sf-symbols and snip.
2. **gitleaks on the Mac.** No local use was found. The secrets check runs in GitHub Actions and needs no local copy. Recommended: remove it on the Mac. It stays on Windows, where it is in the Scoop manifest, and moves to mise there.
3. **iMCP.** It is running and used daily, but the agents repo lists it in `catalog/retired.toml`. Keep the app, or retire it?

## Settled

**Rules**

- mise owns every tool it can install, including login shells and prompt tools. Scoop or Homebrew only when mise cannot.
- A move changes the owner, never which machine has the tool.
- Be aggressive. When something stands in the way of the rule, remove or change it.
- No hold list. Updates cover everything.
- No stale entries. A removed server, key, hook or skill disappears from every client on the next apply.
- This repo takes commits straight to `main`.
- `~/.dotfiles-agents` stays a separate repo. Its Python sync engine is replaced by mise. The Python gate stays for now.
- Native Linux stays a supported target.

**Removed on both machines**

- Neovim. Its config stays in Git history. The editor is `code --wait`.
- Herdr. The sessions inside the Mac's Herdr server are stale and can be ended.
- opencode, including its `python-clean.ts` plugin.
- Old Rust toolchains. au05-companion moves to stable.

**Removed on Windows**

- WSL2: the `Ubuntu` distro holds nothing to keep. The WSL feature stays on for Docker Desktop.
- Moshi and the SSH server. The SSH client, `ssh-agent` and keys stay.
- Scoop gcc and cmake.

**Removed on the Mac**

- gopass, litellm, ccusage, ghcup with `~/.ghcup` and the SuperCollider cask (Tidal is not used), the WezTerm cask (only Ghostty is used), cbonsai, dive, git-filter-repo, ascii-image-converter, and the formulae listed for removal in [mac-homebrew.md](mac-homebrew.md).
- Hermes, moved to the Trash on 21 December 2026.
- The broken project virtual environments are not rebuilt. They are left where they are.

**Moved**

- LocalSend on Windows goes to mise through `github:localsend/localsend`. On the Mac it stays a Homebrew cask, because the release is a `.dmg`.
- tflint and git-lfs on the Mac go to mise.
- mise on the Mac leaves Homebrew and becomes standalone.

**Configuration**

- Dotter is replaced by mise dotfiles if the step 5 proof of concept passes, with real symlinks on Windows.
- A base global Git ignore lives in `common/git/ignore` and deploys as a copy to `~/.config/git/ignore`.
- `.gitignore` is trimmed to what this repo can produce.
- Per-machine values in the agents repo: non-secret choices go in a committed file per machine, `mise.<role>.toml`, selected by `MISE_ENV`. Role names, not hostnames, because the repo is public. A gitignored `mise.local.toml` holds private paths.
- Secrets never go in a tracked file. They come from Keychain on the Mac and user environment variables on Windows. A generated client config may hold a token when the client needs it there, at mode 0600 and outside Git.

**Done**

- The gate change from 18 December is committed and pushed in `~/.dotfiles-agents` (`08bc694`).
- `catalog/local.toml.bak-hq` is deleted.
- The owner approved pushing the eight unpushed commits in the Mac `vendor/` repos. That happens in step 4.
