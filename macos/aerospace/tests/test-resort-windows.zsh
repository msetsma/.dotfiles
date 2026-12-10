#!/bin/zsh
emulate -LR zsh
setopt errexit nounset pipefail
DIR="${0:A:h}"
export AERO="$DIR/fake-aero.zsh" FAKE_CALLS="$(mktemp)"
trap 'rm -f "$FAKE_CALLS"' EXIT
T=$'\t'
N=$'\n'

# Safari stray on H goes home, Ghostty on scratch 3 stays, Teams already home.
# H keeps 1 window after the move so its layout is untouched. B gets 2
# windows on the built-in, which is h_tiles but should be h_accordion.
export FAKE_WINDOWS="1${T}Safari${T}H${N}2${T}T3 Code (Nightly)${T}H${N}3${T}Ghostty${T}3${N}4${T}Microsoft Teams${T}M${N}5${T}Safari${T}B"
export FAKE_WORKSPACES="H${T}DELL U3415W${T}h_tiles${N}B${T}Built-in Retina Display${T}h_tiles${N}3${T}DELL U3415W${T}h_tiles${N}M${T}Built-in Retina Display${T}h_accordion"
"$DIR/../resort-windows.sh"
expected="move-node-to-workspace --window-id 1 B${N}flatten-workspace-tree --workspace B${N}layout --window-id 5 h_accordion"
if [[ "$(<$FAKE_CALLS)" != "$expected" ]]; then
	print -u2 -- "got:"; cat "$FAKE_CALLS" >&2; exit 1
fi

# Everything home and layouts right: zero calls.
: > "$FAKE_CALLS"
export FAKE_WINDOWS="2${T}T3 Code (Nightly)${T}H${N}4${T}Microsoft Teams${T}M"
"$DIR/../resort-windows.sh"
[[ ! -s "$FAKE_CALLS" ]]

print -- "resort-windows tests passed"
