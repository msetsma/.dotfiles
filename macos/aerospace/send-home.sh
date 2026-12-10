#!/bin/zsh
# cmd-m replacement: send the focused window to its app home (homes.zsh)
# instead of minimizing. Apps with no home go to the first empty workspace.

emulate -LR zsh
setopt pipefail

AERO="${AERO:-/opt/homebrew/bin/aerospace}"
source "${0:A:h}/homes.zsh"

IFS=$'\t' read -r wid app ws <<< "$("$AERO" list-windows --focused --format "%{window-id}%{tab}%{app-name}%{tab}%{workspace}")"
[[ -z "$wid" ]] && exit 0

home="${APP_HOME[$app]-}"
if [[ -z "$home" ]]; then
	exec "${0:A:h}/move-window-to-empty-workspace.sh"
fi
[[ "$ws" == "$home" ]] && exit 0
"$AERO" move-node-to-workspace --window-id "$wid" "$home"
