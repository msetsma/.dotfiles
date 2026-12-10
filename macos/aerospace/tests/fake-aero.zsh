#!/bin/zsh
# Fake aerospace: list-* print canned output from env, everything else is logged.
case "$1" in
	list-windows) print -rn -- "$FAKE_WINDOWS" ;;
	list-workspaces) print -rn -- "$FAKE_WORKSPACES" ;;
	*) print -r -- "$*" >> "$FAKE_CALLS" ;;
esac
