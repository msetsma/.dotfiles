#!/bin/zsh
# Every home in homes.zsh has a hotkey workspace rule in aerospace.toml.
emulate -LR zsh
setopt errexit nounset pipefail
DIR="${0:A:h}"
source "$DIR/../homes.zsh"
toml="$(<$DIR/../aerospace.toml)"
for app home in "${(@kv)APP_HOME}"; do
	[[ "$toml" == *"move-node-to-workspace"*"$home\""* ]] || { print -u2 "no route to $home ($app)"; exit 1; }
	[[ "$toml" == *"$home = ["* ]] || { print -u2 "no monitor assignment for $home"; exit 1; }
done
print -- "homes tests passed"
