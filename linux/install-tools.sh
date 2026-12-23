#!/usr/bin/env bash
# Native Linux packages and extras, called from scripts/platform.sh.

# Detects dnf, apt, or pacman and installs what mise cannot: the shell, build
# toolchain, desktop helpers, Ghostty and VS Code. CLI tools come from mise
# (common/mise/config.toml). Safe to re-run: every step skips what is already
# present, and on dnf and apt sudo is only used when something is missing.
set -euo pipefail

DOTFILES="${DOTFILES:-$HOME/.dotfiles}"
HOSTNAME_TARGET="mitch-linux"
NERD_FONTS=("FiraCode" "JetBrainsMono" "Hack")
NERD_FONTS_VERSION="v3.4.0"

log() { printf '\n--- %s ---\n' "$*"; }
has() { command -v "$1" >/dev/null 2>&1; }

detect_pm() {
  if has dnf; then echo dnf
  elif has apt-get; then echo apt
  elif has pacman; then echo pacman
  else
    echo "No supported package manager (dnf, apt, pacman) found" >&2
    exit 1
  fi
}

# ---------- distro packages ----------

# Print the packages that are not installed yet
missing_pkgs() {
  local query="$1" pkg
  shift
  for pkg in "$@"; do
    $query "$pkg" >/dev/null 2>&1 || echo "$pkg"
  done
}

install_dnf() {
  local pkgs
  mapfile -t pkgs < <(missing_pkgs "rpm -q" \
    zsh git curl unzip \
    gcc gcc-c++ make cmake pkgconf-pkg-config openssl-devel \
    wl-clipboard xdg-utils)
  (( ${#pkgs[@]} == 0 )) || sudo dnf install -y "${pkgs[@]}"
  # Ghostty is not in the Fedora repos yet
  if ! has ghostty; then
    sudo dnf copr enable -y scottames/ghostty
    sudo dnf install -y ghostty
  fi
  # VS Code comes from Microsoft's own repo, so dnf upgrades keep it current
  if ! rpm -q code >/dev/null 2>&1; then
    sudo rpm --import https://packages.microsoft.com/keys/microsoft.asc
    printf '%s\n' '[code]' 'name=Visual Studio Code' \
      'baseurl=https://packages.microsoft.com/yumrepos/vscode' 'enabled=1' \
      'gpgcheck=1' 'gpgkey=https://packages.microsoft.com/keys/microsoft.asc' \
      | sudo tee /etc/yum.repos.d/vscode.repo >/dev/null
    sudo dnf install -y code
  fi
}

install_apt() {
  local pkgs
  mapfile -t pkgs < <(missing_pkgs "dpkg -s" \
    zsh git curl unzip \
    build-essential cmake pkg-config libssl-dev \
    wl-clipboard xdg-utils)
  if (( ${#pkgs[@]} > 0 )); then
    sudo apt-get update
    sudo apt-get install -y "${pkgs[@]}"
  fi
  if ! has ghostty; then
    # Community .deb builds: https://github.com/mkasberg/ghostty-ubuntu
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/mkasberg/ghostty-ubuntu/HEAD/install.sh)"
  fi
  # VS Code: the .deb adds Microsoft's apt repo, so apt upgrades keep it current
  if ! dpkg -s code >/dev/null 2>&1; then
    local deb
    deb="$(mktemp --suffix=.deb)"
    curl -fsSL -o "$deb" 'https://update.code.visualstudio.com/latest/linux-deb-x64/stable'
    chmod 644 "$deb"
    sudo apt-get install -y "$deb"
    rm -f "$deb"
  fi
}

install_pacman() {
  sudo pacman -Syu --needed --noconfirm \
    zsh git curl unzip \
    base-devel cmake openssl \
    ghostty code \
    wl-clipboard xdg-utils
}

# ---------- gap fillers (no mise entry yet) ----------

install_fallbacks() {
  log "Filling gaps from go"
  has gopass || go install github.com/gopasspw/gopass@latest
}

install_fonts() {
  local font_dir="$HOME/.local/share/fonts"
  mkdir -p "$font_dir"
  for font in "${NERD_FONTS[@]}"; do
    if ls "$font_dir/${font}"*NerdFont* >/dev/null 2>&1; then
      continue
    fi
    log "Installing $font Nerd Font"
    local tmp
    tmp="$(mktemp -d)"
    curl -fsSL -o "$tmp/$font.zip" \
      "https://github.com/ryanoasis/nerd-fonts/releases/download/${NERD_FONTS_VERSION}/${font}.zip"
    unzip -oq "$tmp/$font.zip" -d "$font_dir"
    rm -rf "$tmp"
  done
  fc-cache -f "$font_dir"
}

# ---------- shell + machine setup ----------

setup_shell() {
  local zsh_path
  zsh_path="$(command -v zsh)"
  if [[ "${SHELL:-}" != "$zsh_path" ]]; then
    log "Setting zsh as login shell"
    chsh -s "$zsh_path"
  fi
}

setup_hostname() {
  if [[ "$(hostname)" != "$HOSTNAME_TARGET" ]]; then
    log "Setting hostname to $HOSTNAME_TARGET for the dotfiles deploy"
    sudo hostnamectl set-hostname "$HOSTNAME_TARGET"
  fi
}

setup_lid() {
  local src="$DOTFILES/linux/systemd/10-lid.conf"
  local dest="/etc/systemd/logind.conf.d/10-lid.conf"
  if ! cmp -s "$src" "$dest"; then
    log "Keeping the machine awake with the lid closed on external power"
    sudo install -D -m 644 "$src" "$dest"
    # reload, not restart: a restart can end the desktop session
    sudo systemctl reload systemd-logind
  fi
}

case "$1" in
  packages)
    pm="$(detect_pm)"
    "install_$pm"
    install_fonts
    setup_shell
    setup_hostname
    setup_lid ;;
  extras) install_fallbacks ;;
  *) exit 2 ;;
esac
