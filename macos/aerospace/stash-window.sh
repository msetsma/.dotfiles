#!/bin/zsh
# AeroSpace-friendly replacement for macOS minimize.

emulate -LR zsh
setopt pipefail

AERO="${AERO:-aerospace}"

focused="$($AERO list-windows --focused --format "%{window-id}" 2>/dev/null)"
[[ -z "$focused" ]] && exit 0

wid="$focused"
[[ -z "$wid" ]] && exit 0

target="6"

"$AERO" move-node-to-workspace --window-id "$wid" "$target" >/dev/null 2>&1 || exit 0
"$AERO" layout --window-id "$wid" tiling >/dev/null 2>&1 || true
"$AERO" flatten-workspace-tree --workspace "$target" >/dev/null 2>&1 || true
