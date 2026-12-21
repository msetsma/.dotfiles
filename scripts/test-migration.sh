#!/usr/bin/env bash
# Requires Git Bash on Windows. Only inspect plans, never execute setup or update.
set -euo pipefail
cd "$(dirname "$0")/.."
bash -n scripts/platform.sh
bash -n linux/install-tools.sh
plan=$(mise run --dry-run setup 2>&1)
case "$plan" in
  *'[packages]'*'[deploy]'*'[runtimes]'*'[extras]'*) ;;
  *) echo "$plan" >&2; exit 1 ;;
esac
# Dotter is gone: mise deploys the [dotfiles] entries itself.
if grep -Eiq 'bootstrap|dotter' <<< "$plan" || grep -iq dotter mise.toml scripts/platform.sh scripts/platform.ps1; then
  echo "Dotter is still referenced" >&2
  exit 1
fi
# Read-only: the config must load with every host environment selected.
mise -E mitch-pc,mitch-linux,linux-desktop dotfiles status --json > /dev/null
for task in preview doctor check audit; do
  plan=$(mise run --dry-run "$task" 2>&1)
  if grep -Eq ' (install|upgrade|update|deploy|cleanup|uninstall)( |$)' <<< "$plan"; then
    echo "Unexpected write in $task plan: $plan" >&2
    exit 1
  fi
done
if grep -Ei '(^|[ "])(raycast|swiftbar|sketchybar)([ "[:space:]]|$)' Brewfile ||
   grep -Ei '"Name": "(go|python|ruff|mise)"' windows/scoop.json; then
  echo "Unexpected platform package" >&2
  exit 1
fi
echo "Migration checks passed"
