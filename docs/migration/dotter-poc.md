# Dotter to mise dotfiles: proof of concept

Step 5 of the [migration plan](../migration-plan.md).

Status: migrated on 2026-12-21. The owner approved it with the Linux run still open. The repo, the Windows PC and the Mac deploy with mise `[dotfiles]`, and Dotter is removed from all three (see [Mac result](#mac-result)). Linux followed on 2026-12-22 (see [Linux result](#linux-result)). The sections from "Result" to "Not tested" are the proof of concept as it was written, kept as history: it ran on Windows on 2026-12-21 in scratch clones and scratch homes.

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

## Migration

What the repo holds now, where it differs from the draft above:

- `[dotfiles]` is in the root `mise.toml`, with `dotfiles.windows_symlinks = true`. The Dotter tool entry, the `bootstrap` task and the four `.dotter/*.toml` files are gone.
- Host selection: `scripts/platform.ps1` and `scripts/platform.sh` run `mise -E <hostname> dotfiles ...`, with the short hostname in lowercase. `mise.mitch-pc.toml` holds the Firefox mapping. A host with no file, such as the Mac, loads nothing extra. On `mitch-linux` the script also selects `linux-desktop`, which the two Ghostty entries wait for (`profile = "linux-desktop"`, not the draft's `desktop`).
- `preview` prints "Nothing pending" when `mise dot status --missing` exits 0, else the output of `mise dot diff`. It exits 0 either way. `deploy` is `mise dot apply --yes`, so a copy that was edited in place (`~/.config/git/ignore`) is overwritten: read `preview` first.
- The palette table is `[theme]` in `common/theme/catppuccin-mocha.toml`. The first line of each themed file is `{%- set theme = read_toml(path="common/theme/catppuccin-mocha.toml")["theme"] -%}`.
- `common/mise/.gitignore` ignores everything in that folder but itself, `config.toml`, `mise.lock` and `locks/`.

### Windows result

Reference and results are in `~/.migration-baseline/2026-12-21/` on the PC (`dotter-state-windows.txt`, `mise-state-windows-stage-a.txt`, `mise-state-windows.txt`).

- First deploy, with only the Tera conversion: 72 of Dotter's 81 targets kept their type, link target and SHA256, including all five copies and templates. The other nine: the 8 files of `~/.config/mise` are now reached through one junction, same SHA256, and the dangling `witr-fzf` link is gone, as Dotter would have removed it.
- mise also removed two dangling links from older deploys that Dotter's cache did not list: `~/.config/zsh/functions/set_theme` and `~/.config/komorebi/komorebi.bar.monitor1.json`. The Mac may show the same kind of "stale link to remove" lines.
- `~/.config/mise` held Dotter's 8 links and one empty folder chain (`locks/npm-agentclientprotocol-claude-agent-acp/0.118.1`). Both were removed before the apply.
- Line endings: on the PC 13 `.ps1` and `.ahk` files were LF and `wezterm.lua` was CRLF in the working tree, against `.gitattributes`. The index was already right, so nothing is committed for it: the working tree was rewritten to what a fresh clone checks out. The second deploy then changed three files: `profile.ps1` and `05-theme.ps1` became CRLF, `wezterm.lua` became LF, and the two templates gained their reworded comment line. `windows/komorebi/komorebi.json` and `windows/whkdrc/whkdrc` are CRLF in the index, check out the same everywhere, and were left alone.

### Mac result

Run on 2026-12-21 with mise 2026.12.14, following the [Mac steps](#mac-steps) below. Nothing in the repo needed a macOS fix. Reference and results are in `~/.migration-baseline/2026-12-21/` on the Mac (`dotter-state-mac.txt`, `mise-state-mac.txt`, `restore-config-mise-links.sh`, `dotter-local-state-mac/`).

- The first preview showed exactly the two expected entries: `~/.config/mise` (exists but is not a symlink) and the reworded comment line in `~/.config/ghostty/config`. No stale links: Dotter's cache listed no dangling targets.
- `~/.config/mise` held Dotter's 8 links and the same empty folder chain as on the PC (`locks/npm-agentclientprotocol-claude-agent-acp/0.118.1`), nothing else. The removal and the first deploy ran back to back, so shims were without a global config for under a second.
- The second deploy said "all files are applied" and preview said "Nothing pending".
- Compare, 75 of 75 targets: 61 rows identical. The other 14, all expected: the 8 files under `~/.config/mise` are now reached through the folder link (same SHA256); `~/.config/ghostty/config` differs only in its first line (putting the old comment back reproduces Dotter's SHA256); `uv.toml`, `.zshenv`, `rld`, `glance.yml` and `releases.yml` have a new SHA256 behind an unchanged link because the migration commits edited them. The Claude theme and `~/.config/git/ignore` are byte identical. `~/Library/LaunchAgents` is unchanged.
- Verified: `mise ls --missing` empty after `mise install` from `~`, `git status` clean but for `.dotter/`, `mise run doctor` ("No problems found"), fresh `zsh -lc` and `zsh -lic` without errors, every LaunchAgent from the step 0 baseline still loaded (`local.aerospace-watch` was already removed before this run, as [decisions.md](decisions.md) plans), mise shims resolve from `/` with an empty environment, MCP ports 8101 to 8103 return 401, qmd health 200, Phoenix 200, `ghostty +validate-config` clean, `pytest scripts/update` (50 passed, 1 skipped), `scripts/test-migration.sh` and `mise run check` exit 0.
- Dotter 0.13.4 is uninstalled and `~/.dotfiles/.dotter` moved to the baseline folder. The way back was not needed.

### Mac steps

Run on the Mac on 2026-12-21 (see [Mac result](#mac-result)); kept as the record. After a `git pull` the old links keep working, because they point at files that still exist, but `mise run deploy` uses the new config. Run these in order on the Mac and stop at anything unexpected.

1. Record the reference before pulling. Dotter's cache is not tracked, so the pull leaves it in place.

   ```sh
   base=~/.migration-baseline/2026-12-21; mkdir -p "$base"
   cp -p ~/.dotfiles/.dotter/cache.toml "$base/dotter-cache-mac.toml"
   state() {
     sed -nE 's/^".*" = "(.*)"$/\1/p' "$base/dotter-cache-mac.toml" | sort | while IFS= read -r t; do
       if [ -L "$t" ] && [ ! -e "$t" ]; then printf '%s\tlink\t%s\tDANGLING\n' "$t" "$(readlink "$t")"
       elif [ -L "$t" ]; then printf '%s\tlink\t%s\t%s\n' "$t" "$(readlink "$t")" "$(shasum -a 256 < "$t" | cut -d' ' -f1)"
       elif [ -f "$t" ]; then printf '%s\tfile\t\t%s\n' "$t" "$(shasum -a 256 < "$t" | cut -d' ' -f1)"
       else printf '%s\tMISSING\n' "$t"; fi
     done
   }
   state > "$base/dotter-state-mac.txt"; wc -l "$base/dotter-state-mac.txt"
   ```

2. `cd ~/.dotfiles && git pull --rebase`, then `mise trust` and `mise --version` (2026.12.11 or newer).
3. `mise run preview`. Expect `~/.config/mise` as "exists but is not a symlink", `~/.config/ghostty/config` with one changed comment line, and perhaps "stale link to remove" lines for dangling links. Anything else: stop.
4. Check `~/.config/mise`. Every file in it must be a link into `~/.dotfiles/common/mise` (the proof of concept counted 8). If the second command prints anything, stop and report it.

   ```sh
   find ~/.config/mise -type l -exec sh -c 'printf "%s -> %s\n" "$1" "$(readlink "$1")"' _ {} \;
   find ~/.config/mise ! -type d ! -lname "$HOME/.dotfiles/common/mise/*"
   ```

5. Remove those links and the empty folders. `rmdir` fails on a folder that still holds something, which is the wanted safety.

   ```sh
   find ~/.config/mise -type l -lname "$HOME/.dotfiles/common/mise/*" -delete
   find ~/.config/mise -depth -type d -exec rmdir {} \;
   ```

6. `mise run preview` again (`~/.config/mise` is now "missing"), then `mise run deploy`. A second `mise run deploy` must say "all files are applied" and `mise run preview` must say "Nothing pending".
7. Compare: `state > "$base/mise-state-mac.txt"; diff "$base/dotter-state-mac.txt" "$base/mise-state-mac.txt"`. Expected differences only: the `~/.config/mise/*` rows turn from `link` to `file` with the same SHA256 (they are reached through the folder link, and `readlink ~/.config/mise` prints the repo folder), `~/.config/ghostty/config` has a new SHA256 (the comment line), dangling rows turn to `MISSING`, and files this change edited have a new SHA256 behind an unchanged link (`uv.toml`, `.zshenv`, `rld`, `glance.yml`, `releases.yml`).
8. Verify: `cd ~ && mise install && mise ls --missing` (empty), `git -C ~/.dotfiles status --short` (only `?? .dotter/`), `mise -C ~/.dotfiles run doctor`, `zsh -lic 'whence -w update'` with no error output, and the LaunchAgents still loaded: `launchctl list local.qmd.notes`, `launchctl list local.qmd.notes-embed`, `launchctl list com.msetsma.entra-cache-refresh` and `curl -sSg http://[::1]:8181/health`. The plists are the same links as before, so nothing needs a reload.
9. Remove Dotter: `mise uninstall github:SuperCuber/dotter@0.13.4`, then move the untracked `~/.dotfiles/.dotter` folder (Dotter's cache) into `$base`.

Way back, on either machine: `git revert --no-edit d353aba^..8349aac` (the three migration commits: Dotter cannot render the Tera lines), `mise install github:SuperCuber/dotter@0.13.4`, remove the `~/.config/mise` folder link (`rm ~/.config/mise` on the Mac, never `rm -r`), then `mise exec -- dotter deploy`. It was not needed on Windows.

### Linux result

Run on 2026-12-22 on `mitch-linux` (Fedora 43, GNOME, linux-surface kernel) with mise 2026.12.14, following the [Mac steps](#mac-steps). Reference and results are in `~/.migration-baseline/2026-12-22/` there.

- `os = "linux"` matches, `uname -n` gives `mitch-linux`, and the `linux-desktop` environment selects both Ghostty entries.
- The first preview showed the expected `~/.config/mise`, the Ghostty template and the missing Git ignore copy, plus new and stale zsh links, because the machine was 98 commits behind.
- `~/.config/mise` held one Dotter link. After its removal the deploy applied cleanly and preview said "Nothing pending".
- mise only cleans stale links inside the folders it manages, so 27 dangling Dotter links for retired tools (Neovim, tmux, Herdr, Moshi, stylua, `.hushlogin`) were removed by hand.
- `~/.zshenv` from the old setup set only `ZDOTDIR`; it needed the second line that `scripts/platform.sh` writes on a new machine.
- `mise install` dropped the extra Node 26.12.0 entry from `mise.lock`. It was put back; check `git diff` after an install.
