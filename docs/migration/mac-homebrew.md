# Mac Homebrew tools outside the Brewfile

Part of the [migration plan](../migration-plan.md).

Two read-only audits ran on the Mac on 21 December 2026. `brew leaves` returns 55. 20 are Brewfile entries and 35 are not. Every one was installed on request and no other formula needs any of them. Shell history with dates covers only 11 May to 21 December 2026, so "no use found" is weak for anything installed before May.

## Formulae: move to mise

| Tool | Evidence | mise source |
|---|---|---|
| databricks | 30 uses, last on 2 December. `db` alias, MCP server, work Makefile and CI | `aqua:databricks/cli` |
| jq | 3 uses. A work Makefile, two scripts and CI files | Stays in Homebrew. The mise shim would shadow the `/usr/bin/jq` (1.7.1) that macOS ships |
| azure-functions-core-tools@4 | No history. Two work Makefiles run `func start` | `vfox:jdx/vfox-azure-functions-core-tools` (also installs a `createdump` shim) |
| d2 | No history. One README command in the agents repo | `aqua:d2lang/d2` |
| llmfit | 3 uses, last in September | `github:AlexsJones/llmfit` |
| gitleaks | No local use found. Owner: keep it | `aqua:gitleaks/gitleaks` |
| git-lfs | No LFS repo found, but the global Git config sets `filter.lfs.required=true` | `aqua:git-lfs/git-lfs` (also installs an `install.sh` shim from the release folder) |

pnpm (5 uses, last on 9 December) needs no move. Corepack in mise supplies it, at version 12 where Homebrew has 11.

## Formulae: stay in Homebrew

jq, which joined the Brewfile in step 6. openssl and azure-cli, which are Brewfile entries, stay.

## Formulae: remove

| Tool | Evidence |
|---|---|
| semgrep, pulumi, deno, trivy, vhs, tealdeer | No use and no reference that needs the local copy |
| broot, yazi, nnn, dprint, fabric-ai, parallel | No use found, but installed before the history starts |
| cbonsai, dive, git-filter-repo, ascii-image-converter | Owner: not needed |
| witr | No use. Its `witr-fzf` shell function was never used and goes with it |
| cmake-docs | Documentation only |
| wget | No use. Scripts that mention it are SSL test scripts. Was not installed on 21 December |
| zellij | 37 uses, none since 21 May. Its config is already archived |
| ccusage | 3 uses in November. Owner: remove |
| ghcup | Tidal is not used. `~/.ghcup` (2.2 GB) goes with it |
| gopass | Owner: not used. gnupg and 13 libraries are removed with it. Confirm nothing else needs `gpg` first |
| pipx | cookiecutter and litellm are removed with it |
| yarn | Corepack in mise supplies it |
| cloudflared, imagemagick, ghostscript | Owner: remove |

Removing semgrep and pipx also removes Homebrew `python@3.14`. azure-cli keeps `python@3.13`.

Leftover config folders to delete with their tools: `~/.config/{zellij,yazi,broot,dprint}`, `~/.config/SuperCollider`, `~/.config/cabal`, `~/.config/ghc`.

## Casks

Twelve casks are installed outside the Brewfile. The owner confirmed every disposition below. Last opened dates come from Spotlight, which may miss some launches.

| Cask | Evidence | Disposition |
|---|---|---|
| bitwarden | Running, login item, opened 46 times | Keep. Add to the Brewfile |
| obsidian | Running, opened 146 times. The notes MCP works on its vault | Keep. Add to the Brewfile |
| imcp | Running with three servers, login item, opened 55 times | Keep. Add to the Brewfile. Correct its entry in the agents `catalog/retired.toml` |
| capso | Running, login item, installed 10 December | Keep. Add to the Brewfile |
| git-credential-manager | Git's credential helper for Azure DevOps in `~/.gitconfig`. Installed 2.8.0, cask ships 3.0.2 | Keep. Add to the Brewfile |
| tflint | Never used. In the registry as `aqua:terraform-linters/tflint` | Move to mise. Owner decided |
| wezterm@nightly | Last opened August 2025 | Remove. Owner decided |
| supercollider | Never opened. Part of the Tidal setup | Remove. Owner decided |
| kap | Last opened August 2025. Capso and Shottr cover it | Remove |
| github | Opened 3 times, last in March | Remove |
| sf-symbols | Never opened | Remove |
| snip | 4 uses, all on 11 May. Not in the registry | Remove |

LocalSend is also installed as a cask outside the Brewfile. The release is a `.dmg`, which mise cannot install. It stays a cask and is added to the Brewfile.

## Taps

Eight taps sit outside the Brewfile: azure/functions, databricks/tap, edouard-claude/tap (snip), jesseduffield/lazydocker, mattt/tap (imcp), pulumi/tap, terraform-linters/tap (tflint), thezoraiz/ascii-image-converter. Each one goes when its last formula or cask moves or is removed. mattt/tap stays if iMCP stays.

## Step 6 result

Done on the Mac on 21 December 2026.

- Moved to mise: starship, bat, eza, fd, fzf, ripgrep, fastfetch, bottom, gh, lazygit, lazydocker, d2, gitleaks, git-lfs (shared entries widened to macOS), cmake (`aqua:Kitware/CMake`), llmfit, databricks, func and tflint (Mac-only entries). shellcheck and golangci-lint added. coreutils not added: see the checklist.
- mise is standalone in `~/.local/bin/mise` and every shim links there. `.zprofile` appends `~/.local/bin` to a login shell's PATH.
- gh's Git credential helper now calls the mise shim, not `/opt/homebrew/bin/gh`.
- `brew leaves` is azure-cli, jq and ffmpeg. ffmpeg was installed for vhs, is marked as installed on request, and has no decision yet.
- sf-symbols is still installed: its uninstall runs `sudo rm`.
- Taps left: nikitabobko/tap and mattt/tap.
- Leftover folders went to `~/.Trash/step6-2026-12-21`, not deleted.
