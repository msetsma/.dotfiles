# General tools: copy, archive, rld, update, ruff helpers, emoji2ascii.

use std/clip

# Copy piped input to the clipboard (OSC 52, works over SSH too)
def copy []: any -> nothing {
    $in | into string | clip copy52
}

# Copy the eza tree of the current directory
def ltcopy []: nothing -> nothing {
    ^eza --tree | copy
}

# Fuzzy multi-select entries in the current dir and move them to ~/ARCHIVE
def archive []: nothing -> nothing {
    let archive_dir = $nu.home-dir | path join ARCHIVE
    mkdir $archive_dir

    let picks = ls --all | get name
        | str join "\n"
        | ^fzf --multi --prompt 'archive > ' --header 'tab: multi-select' --preview-window right:60%:wrap --preview 'bat --color=always --style=numbers {} 2>nul || eza --icons --tree --level=2 --color=always {}'
        | lines
    if ($picks | is-empty) { print "No items selected"; return }

    for item in $picks {
        mv $item $archive_dir
        print $"(ansi green)✓(ansi reset) Archived: (ansi cyan)($item)(ansi reset)"
    }
    print $"\n($picks | length) items moved to (ansi cyan)($archive_dir)(ansi reset)"
}

# Reload the shell; optionally redeploy dotfiles or regenerate tool init files
def rld [
    --deploy  # run dotter first
    --regen   # regenerate starship/zoxide/carapace/vivid init files
]: nothing -> nothing {
    if $deploy {
        print "deploying dotfiles..."
        ^mise -C ($nu.home-dir | path join .dotfiles) run deploy
        if $env.LAST_EXIT_CODE != 0 { return }
    }
    if $regen {
        let vendor_dir = $nu.vendor-autoload-dirs | last
        [starship zoxide carapace vivid] | each {|t| $vendor_dir | path join $"($t).nu" } | where { path exists } | each { rm $in } | ignore
    }
    print "Reloading nu..."
    exec $nu.current-exe
}

def update []: nothing -> nothing {
    let root = ($nu.home-dir | path join .dotfiles)
    ^mise -C $root run check
    if $env.LAST_EXIT_CODE != 0 { return }
    if ((input "Apply updates now? [y/N] ") in ["y" "Y"]) {
        ^mise -C $root run update
    }
}

# ruff check --fix, then ruff format (default target: .)
def ruff-fmt [...targets: path]: nothing -> nothing {
    let targets = $targets | default --empty ["."]
    ^ruff check --fix ...$targets
    if $env.LAST_EXIT_CODE != 0 { return }
    ^ruff format ...$targets
}

# ruff check without fixes (default target: .)
def ruff-lint [...targets: path]: nothing -> nothing {
    ^ruff check ...($targets | default --empty ["."])
}

# Render an emoji (via noto-emoji) or an image file as colored ASCII art
def emoji2ascii [
    input: string  # emoji or image path
    width: int = 40
]: nothing -> nothing {
    let img = if ($input | path exists) { $input } else {
        let img = $nu.temp-dir | path join emoji.png
        let code = $input | _first-codepoint-hex
        http get --raw $"https://raw.githubusercontent.com/googlefonts/noto-emoji/main/png/128/emoji_u($code).png" | save --force $img
        $img
    }
    ^ascii-image-converter $img -C -W $width
}

# Lowercase hex codepoint of the first character (decodes the UTF-8 bytes)
def _first-codepoint-hex []: string -> string {
    let bytes = $in | split chars | first | encode utf-8 | encode hex | split chars | chunks 2 | each { str join | into int --radix 16 }
    let lead_bits = 7 - ($bytes | length | if $in == 1 { 0 } else { $in })
    $bytes | skip 1 | reduce --fold (($bytes | first) mod (2 ** $lead_bits)) {|b, acc| $acc * 64 + ($b mod 64) }
    | format number | get lowerhex | str replace "0x" ""
}
