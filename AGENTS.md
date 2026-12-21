# AGENTS.md

Guidance for coding agents working in this repo. See [README.md](README.md) for layout and setup.

## Git workflow

- Personal, single-user repo: commit and push **straight to `main`**. No feature branches or PRs unless asked.
- Only commit or push when the user asks.
- Conventional commits: `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`, `test:`, with an optional scope (`feat(glance): ...`).
- No em or en dashes in prose, comments, or commit messages.

## Layout

- `common/`: configs shared across platforms (CLI tools, plus zsh for macOS and Linux). Native Windows uses PowerShell 7 (`windows/powershell/`).
- `macos/`, `linux/`, `windows/`: platform layer. `linux/` is native Linux (GNOME, Surface Pro 7). `windows/wsl/.wslconfig` stays only because Docker Desktop runs on WSL2.
- Tools: mise first (`common/mise/config.toml`), then `windows/scoop.json` or `Brewfile` for what mise cannot install; Linux packages come from `linux/install-tools.sh`.
- `.dotter/`: dotter deploy config (`global.toml`, per-host `<hostname>.toml`). Add new files here to deploy them.
- `mise.toml`: run `mise tasks`. Use `mise run preview` before `mise run deploy`.

## Gotchas

- **Line endings:** shell scripts must stay LF (`.gitattributes`); macOS, Linux and Git Bash on Windows all run them.
- **dotter templating:** files containing `{{ }}` (e.g. Glance Go templates) must be deployed with `type = "symbolic"` or dotter's handlebars pass mangles them.
- **Glance (Windows):** `~/.glance/glance.yml` is a symlink into this repo, and Glance's file watcher misses edits made through it. After editing, validate and restart:

  ```sh
  ~/.glance/glance.exe --config ~/.glance/glance.yml config:validate
  ```

  then restart it through its scheduled task (`windows/glance/register-task.ps1`), never by launching `glance.exe` from a shell:

  ```powershell
  Stop-Process -Name glance; Start-Sleep 2; Start-ScheduledTask Glance
  ```

  Widgets load async from `/api/pages/home/content/`, so check that endpoint (not `/`) to verify a change.
- **Glance tokens:** the GitHub widgets read `GITHUB_TOKEN` (personal, `msetsma`) and `GITHUB_TOKEN_WORK` (`msetsma-steelcase`, SSO-authorized for the Steelcase enterprise). Glance refuses to start if either is unset, and a newly set user variable only reaches a Glance started after it.
- **Glance bookmarks:** manage with `uv run common/glance/glance_add.py add|rm|ls`; groups are kept alphabetical.

- **Linux:** `scripts/platform.sh` hands Linux package work to `linux/install-tools.sh`; the dotter packages are `linux` plus `linux-desktop` (GNOME desktop).
- **Ghostty:** `common/ghostty/config` is the shared base; it includes `platform` from `macos/ghostty/` or `linux/ghostty/`.
- **PowerShell 7:** `windows/powershell/profile.ps1` deploys as a copy to `~/Documents/PowerShell/profile.ps1` and dot-sources `~/.config/powershell/conf.d/*.ps1` in name order. It returns early under `-NonInteractive` so agents and scripts keep stock `cat`/`ls`. Tool init is cached in `~/.cache/powershell`; run `rld -Regen` after upgrading starship/carapace/vivid. Test with `pwsh -NoLogo -Command '. $PROFILE.CurrentUserAllHosts; ...'`.

## Tests

```sh
uv run --with pytest --with ruamel.yaml pytest common/glance
uv run --with pytest pytest scripts/update
```
