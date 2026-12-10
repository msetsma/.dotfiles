#!/bin/zsh
# Send stray windows to their app home (homes.zsh) and fix home layouts.
# Windows on numbered scratch workspaces stay put, they were placed on purpose.
# Only windows that are off home move, and only layouts that are wrong change.

emulate -LR zsh
setopt pipefail

AERO="${AERO:-/opt/homebrew/bin/aerospace}"
source "${0:A:h}/homes.zsh"

typeset -A count=() sample=()
for record in "${(@f)$("$AERO" list-windows --all --format "%{window-id}%{tab}%{app-name}%{tab}%{workspace}")}"; do
	IFS=$'\t' read -r wid app ws <<< "$record"
	[[ -z "$wid" ]] && continue
	home="${APP_HOME[$app]-}"
	if [[ -n "$home" && "$ws" != "$home" && "$ws" != <-> ]]; then
		"$AERO" move-node-to-workspace --window-id "$wid" "$home" && ws="$home"
	fi
	count[$ws]=$(( ${count[$ws]:-0} + 1 ))
	sample[$ws]="$wid"
done

for record in "${(@f)$("$AERO" list-workspaces --all --format "%{workspace}%{tab}%{monitor-name}%{tab}%{workspace-root-container-layout}")}"; do
	IFS=$'\t' read -r ws monitor current <<< "$record"
	(( ${count[$ws]:-0} < 2 )) && continue
	want="$(monitor_layout "$monitor")"
	[[ "$current" == "$want" ]] && continue
	"$AERO" flatten-workspace-tree --workspace "$ws"
	"$AERO" layout --window-id "${sample[$ws]}" "$want"
done
