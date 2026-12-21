export EDITOR="code --wait"
export VISUAL="code --wait"
export XDG_CONFIG_HOME="$HOME/.config"

# Keep __pycache__ out of the repo. Scripts under ~/.config/bash are symlinks
# into .dotfiles, so bytecode would otherwise land next to the tracked sources
# and be linked into ~/.config/bash on the next deploy.
export PYTHONPYCACHEPREFIX="${XDG_CACHE_HOME:-$HOME/.cache}/python"

export BUN_INSTALL="$HOME/.bun"

typeset -gU path PATH
if [[ -d "$BUN_INSTALL/bin" ]]; then
  path=("$BUN_INSTALL/bin" "${path[@]}")
fi
# mise shims give non-interactive shells the mise runtimes; .zshrc runs `mise activate` for terminal ones
if [[ -d "$HOME/.local/share/mise/shims" ]]; then
  path=("$HOME/.local/share/mise/shims" "${path[@]}")
fi
export PATH

# uv finds mise Pythons through their minor-version links (installs/python/3.14),
# so venvs and uv tools record a home that survives a patch upgrade. This replaces
# PATH for uv's Python search only; uv-managed Pythons are still found.
() {
  local -a pys=(${MISE_DATA_DIR:-$HOME/.local/share/mise}/installs/python/3.<->(N@nOn))
  (( $#pys )) && export UV_PYTHON_SEARCH_PATH=${(j.:.)pys/%//bin}
}

export HOMEBREW_NO_ENV_HINTS=1

# Telemetry Opt-Out (wide spread list, might not have tools installed)
# Last updated: 2026-10-06

export DO_NOT_TRACK=1
export DOTNET_CLI_TELEMETRY_OPTOUT=1
export HOMEBREW_NO_ANALYTICS=1
export NEXT_TELEMETRY_DISABLED=1
export ASTRO_TELEMETRY_DISABLED=1
export NUXT_TELEMETRY_DISABLED=1
export CHECKPOINT_DISABLE=1
export GATSBY_TELEMETRY_DISABLED=1
export TURBO_TELEMETRY_DISABLED=1
export STORYBOOK_DISABLE_TELEMETRY=1
export STORYBOOK_ENABLE_CRASH_REPORTS=0
export WRANGLER_SEND_METRICS=false
export SAM_CLI_TELEMETRY=0
export AZURE_CORE_COLLECT_TELEMETRY=0
export FUNCTIONS_CORE_TOOLS_TELEMETRY_OPTOUT=1
export PP_TOOLS_TELEMETRY_OPTOUT=1
export DOTNET_HTTPREPL_TELEMETRY_OPTOUT=1
export ALGOLIA_CLI_TELEMETRY=0
export GOTELEMETRY=off
export AUTOMATEDLAB_TELEMETRY_OPTOUT=1
export POWERSHELL_TELEMETRY_OPTOUT=1
export OMO_SEND_ANONYMOUS_TELEMETRY=0
# DeepSeek Harness (dsh): any non-empty value hard-disables the OTel session telemetry row
export DSH_TELEMETRY_DISABLED=1
