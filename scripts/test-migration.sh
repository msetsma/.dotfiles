#!/usr/bin/env bash
# Requires Git Bash on Windows. Only inspect plans, never execute setup or update.
set -euo pipefail
cd "$(dirname "$0")/.."
bash -n scripts/platform.sh
bash -n linux/install-tools.sh
plan=$(mise run --dry-run setup 2>&1)
case "$plan" in
  *'[bootstrap]'*'[packages]'*'[deploy]'*'[runtimes]'*'[extras]'*) ;;
  *) echo "$plan" >&2; exit 1 ;;
esac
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
