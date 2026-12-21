# Dotter to mise dotfiles: proof of concept

Step 5 of the [migration plan](../migration-plan.md). Run on Windows on 2026-12-21 in scratch clones and scratch homes. Nothing in the real home changed.

## Result

Windows passes every gate item. The Mac, run on 2026-12-21 in a scratch clone and scratch homes, passes all but one: `apply` will not adopt `~/.config/mise` without `--force`. A Linux fixture is not run yet, so the gate is not met. Dotter stays until it passes.

mise 2026.12.11 needs no experimental flag. Windows needs `dotfiles.windows_symlinks = true`, or `symlink-each` silently copies files.

| Gate item | Windows | Mac | Linux |
|---|---|---|---|
| Targets, file type and link target match Dotter (81 of 81 on Windows, 75 of 75 on the Mac) | pass | pass | open |
| Rendered templates byte identical | pass | pass | open |
| `apply` adopts Dotter's links without `--force`, and can be undone | pass | fail for `~/.config/mise`, the other 18 entries pass; undo passes | open |
| Source edit, new file, deleted source, second apply | pass | pass | open |
| Real symlinks without elevation | pass | n/a | n/a |
| Host-specific Firefox mapping | pass | n/a | n/a |
| `linux` and `linux-desktop` split | n/a | n/a | written; emulated on the Mac, 49 of 49 match; not run on Linux |
| New lock folder lands in the repo | pass with a folder link | pass with a folder link | open |

## Findings that shape the migration

- **Mac adoption.** Dotter made `~/.config/mise` a real folder holding its 8 file links, so `apply` refuses the folder link without `--force`. Nothing else lives there: delete those 8 links, then `apply` adopts everything. `unapply` also removes the links Dotter made, and `dotter deploy` puts all 75 back with identical renders.
- **Mac scratch runs.** `dot status` and `apply --dry-run` print targets as `~`. With `HOME` set to a scratch folder, every entry reports `missing` there, which proves no target is in the real home.
- **Lock tree.** Per-file links lose a new lock folder, with Dotter and with mise. `~/.config/mise` must be one folder link (`mode = "symlink"`, a junction on Windows). Everything mise writes there then lands in `common/mise`, so the repo needs ignore rules for files such as `config.local.toml`.
- **Host file.** mise has no file per hostname. Use `-E <host>` in the tasks. `.miserc.local.toml` is ignored under `mise -C`.
- **Templates.** Each of the four themed files loads the palette itself with a first line of `{%- set theme = read_toml(path="common/theme/catppuccin-mocha.toml")["common"]["variables"]["theme"] -%}`. Only `mode = "template"` entries are rendered, which ends the Glance `{{ }}` gotcha.
- **Deleted source.** A single-file entry whose source is gone makes `apply` fail until the entry is removed.
- **Partial apply.** A template error stops `apply` after earlier entries are already linked.
- **Line endings.** `05-theme.ps1` and `profile.ps1` are LF on disk and `wezterm.lua` is CRLF, against `.gitattributes`. A fresh clone renders different bytes with either tool. Fix before comparing on another machine.
- **Scripts.** PowerShell expands `~` in mise arguments to the real home. Use absolute paths.
- **Tasks.** preview is `mise -E <host> dot status --missing` or `dot diff` (`apply --dry-run` does not render templates). deploy is `mise -E <host> dot apply --yes`.

## Size of the change

About 20 files, and the four tracked `.dotter/*.toml` files go. `mise.toml`, both `scripts/platform.*`, the four template sources, README, `AGENTS.md`, the platform READMEs and `.gitignore`. The `preview`, `deploy` and `doctor` task names stay, so `rld` keeps working.

## Draft config

For the repo `mise.toml`:

```toml
[settings]
dotfiles.windows_symlinks = true

[dotfiles]
"~/.cargo" = { source = "common/cargo", mode = "symlink-each" }
"~/.config/fastfetch" = { source = "common/fastfetch", mode = "symlink-each" }
"~/.config/mise" = { source = "common/mise", mode = "symlink" }
"~/.config/starship.toml" = "common/starship/starship.toml"
"~/.config/zsh" = { source = "common/zsh", mode = "symlink-each" }
"~/.config/bash" = { source = "common/bash", mode = "symlink-each" }
"~/.config/uv" = { source = "common/uv", mode = "symlink-each" }
"~/.config/git/ignore" = { source = "common/git/ignore", mode = "copy" }
"~/.claude/themes/dotfiles.json" = { source = "common/claude/theme.json", mode = "template" }

[dotfiles."~/.config/ruff/ruff.toml"]
source = "common/linters/ruff/ruff.toml"
variants = [{ os = "windows", target = "~/AppData/Roaming/ruff/ruff.toml" }, { default = true }]

# windows
[dotfiles."~/AppData/Roaming/Microsoft/Windows/Start Menu/Programs/Startup/startup.vbs"]
source = "windows/startup/startup.vbs"
variants = [{ os = "windows" }]
[dotfiles."~/.config/komorebi"]
source = "windows/komorebi"
mode = "symlink-each"
variants = [{ os = "windows" }]
[dotfiles."~/.config/whkdrc"]
source = "windows/whkdrc/whkdrc"
variants = [{ os = "windows" }]
[dotfiles."~/.config/yasb"]
source = "windows/yasb"
mode = "symlink-each"
variants = [{ os = "windows" }]
[dotfiles."~/.config/wezterm"]
source = "windows/wezterm"
mode = "symlink-each"
exclude = ["wezterm.lua"]
variants = [{ os = "windows" }]
[dotfiles."~/.config/wezterm/wezterm.lua"]
source = "windows/wezterm/wezterm.lua"
mode = "template"
variants = [{ os = "windows" }]
[dotfiles."~/.wslconfig"]
source = "windows/wsl/.wslconfig"
variants = [{ os = "windows" }]
[dotfiles."~/Documents/PowerShell/profile.ps1"]
source = "windows/powershell/profile.ps1"
mode = "copy"
variants = [{ os = "windows" }]
[dotfiles."~/.config/powershell/conf.d"]
source = "windows/powershell/conf.d"
mode = "symlink-each"
exclude = ["05-theme.ps1"]
variants = [{ os = "windows" }]
[dotfiles."~/.config/powershell/conf.d/05-theme.ps1"]
source = "windows/powershell/conf.d/05-theme.ps1"
mode = "template"
variants = [{ os = "windows" }]

# glance: plain links, never templates
[dotfiles."~/.glance/glance.yml"]
source = "common/glance/glance.yml"
variants = [{ os = ["windows", "macos"] }]
[dotfiles."~/.glance/widgets"]
source = "common/glance/widgets"
mode = "symlink-each"
variants = [{ os = ["windows", "macos"] }]
[dotfiles."~/.glance/bookmarks.yml"]
source = "common/glance/bookmarks.yml"
variants = [{ os = ["windows", "macos"] }]
[dotfiles."glance-extra-pages-windows"]
source = "windows/glance/extra-pages.yml"
variants = [{ os = "windows", target = "~/.glance/extra-pages.yml" }]
[dotfiles."glance-extra-pages-macos"]
source = "macos/glance/extra-pages.yml"
variants = [{ os = "macos", target = "~/.glance/extra-pages.yml" }]

# mac, and bottom on linux
[dotfiles.bottom]
source = "common/bottom"
mode = "symlink-each"
variants = [{ os = "macos", target = "~/Library/Application Support/bottom" }, { os = "linux", target = "~/.config/bottom" }]
[dotfiles."~/.config/aerospace"]
source = "macos/aerospace"
mode = "symlink-each"
variants = [{ os = "macos" }]
[dotfiles."~/Library/LaunchAgents"]
source = "macos/launchagents"
mode = "symlink-each"
variants = [{ os = "macos" }]

# ghostty: mac, and the linux desktop profile
[dotfiles."~/.config/ghostty/config"]
source = "common/ghostty/config"
mode = "template"
variants = [{ os = "macos" }, { os = "linux", profile = "desktop" }]
[dotfiles."ghostty-platform-macos"]
source = "macos/ghostty/platform"
variants = [{ os = "macos", target = "~/.config/ghostty/platform" }]
[dotfiles."ghostty-platform-linux"]
source = "linux/ghostty/platform"
variants = [{ os = "linux", profile = "desktop", target = "~/.config/ghostty/platform" }]
```

Host file `mise.mitch-pc.toml`, replacing `.dotter/mitch-pc.toml`:

```toml
[dotfiles]
"~/AppData/Roaming/Mozilla/Firefox/Profiles/2zo01l3k.betterfox/user.js" = "windows/firefox/user.js"
```

## Not tested

A real `mise upgrade` writing the lock, symlinks with Developer Mode off, and a real Linux machine. The Linux run on the Mac rewrote `os = "linux"` to `macos` in a copy of the draft, so it proves the mapping and the `desktop` profile, not Linux itself.
