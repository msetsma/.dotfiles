# Login shells only. On macOS, /etc/zprofile runs path_helper after .zshenv and
# moves user PATH entries behind the system dirs, so put mise shims back in front.
# Shells on a terminal still get `mise activate` from .zshrc, which goes ahead of these.
if [[ -d "$HOME/.local/share/mise/shims" ]]; then
  typeset -gU path PATH
  path=("$HOME/.local/share/mise/shims" "${path[@]}")
  export PATH
fi
# Standalone mise lives in ~/.local/bin. Append it, so nothing loose there shadows a system command.
typeset -gU path PATH
path+=("$HOME/.local/bin")
export PATH
