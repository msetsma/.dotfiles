# App homes, sourced by the aerospace scripts.
# Each home workspace is named after the app's ctrl-alt-cmd hotkey letter.
# Keep in sync with on-window-detected in aerospace.toml (tests/test-homes.zsh checks).

typeset -gA APP_HOME=(
	Ghostty T
	Safari B
	Obsidian N
	Code C
	"Visual Studio Code" C
	"T3 Code (Nightly)" H
	Claude L
	"Microsoft Teams" M
	"Microsoft Outlook" O
)

# Multi-window layout per monitor. Ultrawide splits, everything else stacks.
monitor_layout() {
	case "${1:l}" in
		*u3415w*) print -- h_tiles ;;
		*p2417h*) print -- v_accordion ;;
		*) print -- h_accordion ;;
	esac
}
