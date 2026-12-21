#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
platform=$(uname -s)
if [[ $platform == Linux ]] && grep -qi microsoft /proc/version; then
  platform=WSL
fi

run_dotter() {
  if [[ $platform == WSL ]]; then
    set -- "$@" --cache-file .dotter/cache-wsl.toml --cache-directory .dotter/cache-wsl
  fi
  mise exec -- dotter "$@"
}

packages() {
  case "$platform" in
    Darwin) brew bundle install --no-upgrade --file="$PWD/Brewfile" ;;
    WSL)
      sudo apt-get update
      sudo apt-get install -y zsh fzf ripgrep fd-find bat neovim cmake curl git build-essential pkg-config libssl-dev fastfetch tmux mosh
      if apt-cache show wslu >/dev/null 2>&1; then sudo apt-get install -y wslu; fi ;;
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
    if [[ $platform == WSL ]]; then
      command -v starship >/dev/null || curl -fsSL https://starship.rs/install.sh | sh -s -- -y
      for tool in lazygit lazydocker; do
        command -v "$tool" >/dev/null || go install "github.com/jesseduffield/$tool@latest"
      done
    fi
    if [[ $platform == Darwin ]] && ! command -v coreutils >/dev/null; then
      cargo install coreutils --features macos
    fi
    while read -r tool || [[ -n $tool ]]; do
      [[ -z $tool ]] || uv tool install "$tool"
    done < uv-tools.txt ;;
  platform-list)
    if [[ $platform == Darwin ]]; then brew leaves; brew list --cask
    elif command -v dpkg-query >/dev/null; then dpkg-query -W
    elif command -v rpm >/dev/null; then rpm -qa
    else pacman -Qe; fi ;;
  platform-check)
    if [[ $platform == Darwin ]]; then HOMEBREW_NO_AUTO_UPDATE=1 brew outdated
    elif command -v apt >/dev/null; then apt list --upgradable
    elif command -v dnf >/dev/null; then dnf check-update || [[ $? == 100 ]]
    else pacman -Qu || [[ $? == 1 ]]; fi ;;
  platform-update)
    if [[ $platform == Darwin ]]; then brew update; brew upgrade
    elif command -v apt-get >/dev/null; then sudo apt-get update; sudo apt-get upgrade
    elif command -v dnf >/dev/null; then sudo dnf upgrade
    else sudo pacman -Syu; fi ;;
  wsl-config)
    [[ $platform == WSL ]] || exit 2
    sudo cp windows/wsl/wsl.conf /etc/wsl.conf
    sudo hostnamectl set-hostname mitch-wsl ;;
  linux-desktop|linux-surface)
    [[ $platform == Linux ]] || exit 2
    if [[ $1 == linux-desktop ]]; then bash linux/gnome/settings.sh
    else bash linux/surface/install.sh; fi ;;
  *) echo "Unsupported task on $platform: $1" >&2; exit 2 ;;
esac
