#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
platform=$(uname -s)

run_dotter() {
  mise exec -- dotter "$@"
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
  preview) run_dotter --dry-run --noconfirm ;;
  deploy) run_dotter deploy ;;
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
  platform-check)
    if [[ $platform == Darwin ]]; then brew update --quiet && brew outdated
    elif command -v apt >/dev/null; then apt list --upgradable
    elif command -v dnf >/dev/null; then dnf check-update || [[ $? == 100 ]]
    else pacman -Qu || [[ $? == 1 ]]; fi ;;
  platform-update)
    if [[ $platform == Darwin ]]; then brew update; brew upgrade
    elif command -v apt-get >/dev/null; then sudo apt-get update; sudo apt-get upgrade
    elif command -v dnf >/dev/null; then sudo dnf upgrade
    else sudo pacman -Syu; fi ;;
  linux-desktop|linux-surface)
    [[ $platform == Linux ]] || exit 2
    if [[ $1 == linux-desktop ]]; then bash linux/gnome/settings.sh
    else bash linux/surface/install.sh; fi ;;
  *) echo "Unsupported task on $platform: $1" >&2; exit 2 ;;
esac
