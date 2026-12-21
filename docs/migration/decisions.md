# Decisions

Part of the [migration plan](../migration-plan.md).

## Questions for the owner

None open. The gaps in the [ownership checklist](checklist.md) each need an answer in step 6.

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
- tmux, on every machine including Linux.
- Old Rust toolchains. au05-companion moves to stable.

**Removed on Windows**

- WSL2: the `Ubuntu` distro holds nothing to keep. The WSL feature stays on for Docker Desktop.
- Moshi and the SSH server. The SSH client, `ssh-agent` and keys stay.
- Scoop gcc and cmake.
- zoxide, yazi, AutoHotkey, graphviz, sccache, claude-agent-acp, the uv tool entra-mcp, the npm wrappers in `%APPDATA%\npm`, the VS 2019 build tools and Chocolatey.
- Nushell. PowerShell 7 is the only Windows shell.

**Removed on the Mac**

- gopass, litellm, ccusage, ghcup with `~/.ghcup` and the SuperCollider cask (Tidal is not used), the WezTerm cask (only Ghostty is used), cbonsai, dive, git-filter-repo, ascii-image-converter, and the formulae listed for removal in [mac-homebrew.md](mac-homebrew.md).
- cloudflared, imagemagick, ghostscript, cookiecutter, gh-insights and the `local.aerospace-watch` job.
- The casks kap, github, sf-symbols and snip.
- Hermes, moved to the Trash on 21 December 2026.
- The broken project virtual environments are not rebuilt. They are left where they are.

**Moved**

- LocalSend on Windows goes to mise through `github:localsend/localsend`. On the Mac it stays a Homebrew cask, because the release is a `.dmg`.
- tflint, git-lfs and gitleaks on the Mac go to mise.

**Added at the owner's request**

- Windows: lazydocker and git-lfs through mise, Hack Nerd Font through Scoop, and plain Fira Code into the Scoop manifest.
- Mac: shellcheck, golangci-lint and coreutils through mise.

**Left alone**

- Claude Code and Codex update themselves. Antigravity (`agy`) is installed by hand.
- The loose binaries in the Mac's `~/.local/bin`. A new Mac is coming.
- mise on the Mac leaves Homebrew and becomes standalone.

**Kept on the Mac as Homebrew casks, added to the Brewfile**

- bitwarden, obsidian, capso, git-credential-manager and iMCP. iMCP stays even though the agents repo lists it in `catalog/retired.toml`, so that entry needs correcting.

**Configuration**

- Dotter is replaced by mise dotfiles if the step 5 proof of concept passes, with real symlinks on Windows. Approved and done on Windows on 2026-12-21, before the Linux fixture was run.
- A base global Git ignore lives in `common/git/ignore` and deploys as a copy to `~/.config/git/ignore`.
- `.gitignore` is trimmed to what this repo can produce.
- Per-machine values in the agents repo: non-secret choices go in a committed file per machine, `mise.<role>.toml`, selected by `MISE_ENV`. Role names, not hostnames, because the repo is public. A gitignored `mise.local.toml` holds private paths.
- Secrets never go in a tracked file. They come from Keychain on the Mac and user environment variables on Windows. A generated client config may hold a token when the client needs it there, at mode 0600 and outside Git.

**Done**

- The gate change from 18 December is committed and pushed in `~/.dotfiles-agents` (`08bc694`).
- `catalog/local.toml.bak-hq` is deleted.
- The owner approved pushing the eight unpushed commits in the Mac `vendor/` repos. That happens in step 4.
