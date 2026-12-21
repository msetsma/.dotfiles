# Mac Homebrew tools outside the Brewfile

Part of the [migration plan](../migration-plan.md).

Two read-only audits ran on the Mac on 21 December 2026. `brew leaves` returns 55. 20 are Brewfile entries and 35 are not. Every one was installed on request and no other formula needs any of them. Shell history with dates covers only 11 May to 21 December 2026, so "no use found" is weak for anything installed before May.

## Formulae: move to mise

| Tool | Evidence | mise source |
|---|---|---|
| databricks | 30 uses, last on 2 December. `db` alias, MCP server, work Makefile and CI | `aqua:databricks/cli` |
| jq | 3 uses. A work Makefile, two scripts and CI files | `aqua:jqlang/jq` |
| azure-functions-core-tools@4 | No history. Two work Makefiles run `func start` | `vfox:jdx/vfox-azure-functions-core-tools` |
| cloudflared | No history. One demo script runs it | `aqua:cloudflare/cloudflared` |
| d2 | No history. One README command in the agents repo | `aqua:d2lang/d2` |
| llmfit | 3 uses, last in September | `github:AlexsJones/llmfit` |
| git-lfs | No LFS repo found, but the global Git config sets `filter.lfs.required=true` | `aqua:git-lfs/git-lfs` |

pnpm (5 uses, last on 9 December) needs no move. Corepack in mise supplies it, at version 12 where Homebrew has 11.

## Formulae: stay in Homebrew

| Tool | Why |
|---|---|
| imagemagick | 2 uses in August. Try `aqua:ImageMagick/ImageMagick` first, per the ownership rule. It stays in Homebrew only if that fails |
| ghostscript | Not in the registry. imagemagick needs it for EPS files. Keep or drop the two together |

## Formulae: remove

| Tool | Evidence |
|---|---|
| semgrep, pulumi, deno, trivy, vhs, tealdeer | No use and no reference that needs the local copy |
| broot, yazi, nnn, dprint, fabric-ai, parallel | No use found, but installed before the history starts |
| cbonsai, dive, git-filter-repo, ascii-image-converter | Owner: not needed |
| witr | No use. Its `witr-fzf` shell function was never used and goes with it |
| cmake-docs | Documentation only |
| wget | No use. Scripts that mention it are SSL test scripts |
| zellij | 37 uses, none since 21 May. Its config is already archived |
| ccusage | 3 uses in November. Owner: remove |
| ghcup | Tidal is not used. `~/.ghcup` (2.2 GB) goes with it |
| gopass | Owner: not used. gnupg and 13 libraries are removed with it. Confirm nothing else needs `gpg` first |
| pipx | Move cookiecutter to a uv tool first. litellm is removed, not moved |
| yarn | Corepack in mise supplies it |
| gitleaks | Recommended. See question 2 in the decisions |

Removing semgrep and pipx also removes Homebrew `python@3.14`. azure-cli keeps `python@3.13`.

Leftover config folders to delete with their tools: `~/.config/{zellij,yazi,broot,dprint}`, `~/.config/SuperCollider`, `~/.config/cabal`, `~/.config/ghc`.

## Casks

Twelve casks are installed outside the Brewfile. Last opened dates come from Spotlight, which may miss some launches.

| Cask | Evidence | Disposition |
|---|---|---|
| bitwarden | Running, login item, opened 46 times | Keep. Add to the Brewfile. Awaiting confirmation |
| obsidian | Running, opened 146 times. The notes MCP works on its vault | Keep. Add to the Brewfile. Awaiting confirmation |
| imcp | Running with three servers, login item, opened 55 times | Keep. See question 3 in the decisions |
| capso | Running, login item, installed 10 December | Keep. Add to the Brewfile. Awaiting confirmation |
| git-credential-manager | Git's credential helper for Azure DevOps in `~/.gitconfig`. Installed 2.8.0, cask ships 3.0.2 | Keep. Add to the Brewfile. Awaiting confirmation |
| tflint | Never used. In the registry as `aqua:terraform-linters/tflint` | Move to mise. Owner decided |
| wezterm@nightly | Last opened August 2025 | Remove. Owner decided |
| supercollider | Never opened. Part of the Tidal setup | Remove. Owner decided |
| kap | Last opened August 2025. Capso and Shottr cover it | Remove. Awaiting confirmation |
| github | Opened 3 times, last in March | Remove. Awaiting confirmation |
| sf-symbols | Never opened | Remove. Awaiting confirmation |
| snip | 4 uses, all on 11 May. Not in the registry | Remove. Awaiting confirmation |

LocalSend is also installed as a cask outside the Brewfile. The release is a `.dmg`, which mise cannot install. It stays a cask and is added to the Brewfile.

## Taps

Eight taps sit outside the Brewfile: azure/functions, databricks/tap, edouard-claude/tap (snip), jesseduffield/lazydocker, mattt/tap (imcp), pulumi/tap, terraform-linters/tap (tflint), thezoraiz/ascii-image-converter. Each one goes when its last formula or cask moves or is removed. mattt/tap stays if iMCP stays.
