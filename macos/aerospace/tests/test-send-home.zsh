#!/bin/zsh
emulate -LR zsh
setopt errexit nounset pipefail
DIR="${0:A:h}"
export AERO="$DIR/fake-aero.zsh" FAKE_CALLS="$(mktemp)" FAKE_WORKSPACES=""
trap 'rm -f "$FAKE_CALLS"' EXIT
T=$'\t'

# Homed app off home goes home.
FAKE_WINDOWS="901${T}Safari${T}3" "$DIR/../send-home.sh"
[[ "$(<$FAKE_CALLS)" == "move-node-to-workspace --window-id 901 B" ]]

# Already home: no call.
: > "$FAKE_CALLS"
FAKE_WINDOWS="901${T}Safari${T}B" "$DIR/../send-home.sh"
[[ ! -s "$FAKE_CALLS" ]]

print -- "send-home tests passed"
