#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
platform=$(uname -s)

# Host-only dotfiles live in mise.<hostname>.toml, which -E loads when it exists.
# mitch-linux also selects linux-desktop (GNOME), which the Ghostty entries wait for.
dot_env() {
  local host
  host=$(uname -n | tr '[:upper:]' '[:lower:]')
  host=${host%%.*}
  case "$host" in
    mitch-linux) echo "$host,linux-desktop" ;;
    *) echo "$host" ;;
  esac
}

run_dot() {
  mise -E "$(dot_env)" dotfiles "$@"
}

# status --missing exits 1 when anything is pending. Templates are rendered to compare.
preview() {
  if run_dot status --missing >/dev/null 2>&1; then
    echo 'Nothing pending: every dotfile is deployed.'
  else
    # diff names every pending entry; status is the fallback for a state diff cannot show
    local pending
    pending=$(run_dot diff)
    if [[ -n $pending ]]; then printf '%s\n' 'Pending dotfile changes:' "$pending"; else run_dot status; fi
  fi
}

packages() {
  case "$platform" in
    Darwin) brew bundle install --no-upgrade --file="$PWD/Brewfile" ;;
    Linux) bash linux/install-tools.sh packages ;;
    *) exit 2 ;;
  esac
  local zinit="$HOME/.local/share/zinit/zinit.git"
  [[ -d $zinit ]] || git clone https://github.com/zdharma-continuum/zinit.git "$zinit"
  if [[ ! -e $HOME/.zshenv && ! -L $HOME/.zshenv ]]; then
    printf '%s\n' 'export ZDOTDIR="$HOME/.config/zsh"' '[[ -r "$ZDOTDIR/.zshenv" ]] && source "$ZDOTDIR/.zshenv"' > "$HOME/.zshenv"
  fi
}

case "$1" in
  preview) preview ;;
  deploy) run_dot apply --yes ;;
  packages) packages ;;
  extras) mise exec -- bash scripts/platform.sh install-extras ;;
  install-extras)
    if [[ $platform == Linux ]]; then bash linux/install-tools.sh extras; fi
    if [[ $platform == Darwin ]] && ! command -v coreutils >/dev/null; then
      cargo install coreutils --features macos
    fi
    uv_tools=linux/uv-tools.txt
    if [[ $platform == Darwin ]]; then uv_tools=macos/uv-tools.txt; fi
    if [[ -f $uv_tools ]]; then
      while read -r tool || [[ -n $tool ]]; do
        [[ -z $tool ]] || uv tool install "$tool"
      done < "$uv_tools"
    fi ;;
  platform-list)
    if [[ $platform == Darwin ]]; then brew leaves; brew list --cask
    elif command -v dpkg-query >/dev/null; then dpkg-query -W
    elif command -v rpm >/dev/null; then rpm -qa
    else pacman -Qe; fi ;;
  linux-desktop|linux-surface)
    [[ $platform == Linux ]] || exit 2
    if [[ $1 == linux-desktop ]]; then bash linux/gnome/settings.sh
    else bash linux/surface/install.sh; fi ;;
  *) echo "Unsupported task on $platform: $1" >&2; exit 2 ;;
esac
