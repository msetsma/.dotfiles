# Mac Homebrew tools outside the Brewfile

Part of the [migration plan](../migration-plan.md). This is a recommendation. It waits on question 2 in [decisions.md](decisions.md).

A read-only audit ran on the Mac on 21 December 2026. All 28 tools were installed on request. No other formula needs any of them. Shell history with dates covers only 11 May to 21 December 2026, so "no use found" is weak for anything installed before May.

## Move to mise

| Tool | Evidence | mise source |
|---|---|---|
| databricks | 30 uses, last on 2 December. `db` alias, MCP server, work Makefile and CI | `aqua:databricks/cli` |
| jq | 3 uses. A work Makefile, two scripts and CI files | `aqua:jqlang/jq` |
| azure-functions-core-tools@4 | No history. Two work Makefiles run `func start` | `vfox:jdx/vfox-azure-functions-core-tools` |
| cloudflared | No history. One demo script runs it | `aqua:cloudflare/cloudflared` |
| d2 | No history. One README command in the agents repo | `aqua:d2lang/d2` |
| llmfit | 3 uses, last in September | `github:AlexsJones/llmfit` |
| ccusage | 3 uses in November | Not in the registry. See question 7 |

pnpm (5 uses, last on 9 December) needs no move. Corepack in mise supplies it, so the Homebrew copy is removed.

## Stay in Homebrew

| Tool | Why |
|---|---|
| imagemagick | 2 uses in August. mise offers it only through conda |
| ghostscript | Not in the registry. imagemagick needs it for EPS files. Keep or drop the two together |

## Remove

| Tool | Evidence |
|---|---|
| semgrep, pulumi, deno, trivy, vhs, tealdeer | No use and no reference that needs the local copy |
| broot, yazi, nnn, dprint, fabric-ai, parallel | No use found, but installed before the history starts |
| witr | No use. Its `witr-fzf` shell function was never used and goes with it |
| cmake-docs | Documentation only |
| wget | No use. Scripts that mention it are SSL test scripts |
| zellij | 37 uses, none since 21 May. Its config is already archived |
| pipx | No direct use. Move cookiecutter and litellm to uv tools first |

## Waiting on an answer

- **ghcup.** It manages `~/.ghcup` (GHC 9.10.3). The Neovim Tidal plugin, which is going, and `~/dev/music/Makefile` use it. See question 3.

## LocalSend

Installed on the Mac as the Homebrew cask `localsend`, outside the Brewfile. The release is a `.dmg`, which mise cannot install. It stays a cask and is added to the Brewfile.
