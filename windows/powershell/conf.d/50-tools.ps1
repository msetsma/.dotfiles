# General tools: copy, ltcopy, archive, rld, update, ruff helpers, emoji2ascii.
# Ported from windows/nushell/autoload/40-tools.nu.

# .SYNOPSIS
# Copy piped input to the clipboard (OSC 52 over SSH, so it reaches the client)
function copy {
    $text = ($input | Out-String).TrimEnd("`r", "`n")
    if ($env:SSH_CONNECTION) {
        $b64 = [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($text))
        [Console]::Write("`e]52;c;$b64`a")
    } else {
        Set-Clipboard -Value $text
    }
}

# .SYNOPSIS
# Copy the eza tree of the current directory
function ltcopy { eza --tree | copy }

# .SYNOPSIS
# Fuzzy multi-select entries in the current dir and move them to ~/ARCHIVE
function archive {
    $archiveDir = Join-Path $HOME 'ARCHIVE'
    $null = New-Item -ItemType Directory -Force $archiveDir

    $picks = Get-ChildItem -Force -Name |
        fzf --multi --prompt 'archive > ' --header 'tab: multi-select' --preview-window right:60%:wrap `
            --preview 'bat --color=always --style=numbers {} 2>nul || eza --icons --tree --level=2 --color=always {}'
    if (-not $picks) { Write-Host 'No items selected'; return }

    foreach ($item in @($picks)) {
        Move-Item -LiteralPath $item -Destination $archiveDir
        Write-Host "$($PSStyle.Foreground.Green)✓$($PSStyle.Reset) Archived: $($PSStyle.Foreground.Cyan)$item$($PSStyle.Reset)"
    }
    Write-Host "`n$(@($picks).Count) items moved to $($PSStyle.Foreground.Cyan)$archiveDir$($PSStyle.Reset)"
}

# .SYNOPSIS
# Restart the shell; optionally redeploy dotfiles or regenerate tool init files
function rld {
    param([switch]$Deploy, [switch]$Regen)
    if ($Deploy) {
        Write-Host 'deploying dotfiles...'
        Push-Location ~/.dotfiles
        try { mise run deploy; if ($LASTEXITCODE) { throw "Deploy failed" } } finally { Pop-Location }
    }
    if ($Regen) {
        Get-ChildItem $PowerShellCacheDir -Filter *.ps1 | Remove-Item
    }
    Write-Host 'Reloading pwsh...'
    # No exec in PowerShell: run a fresh shell, then leave this one when it ends
    & (Get-Process -Id $PID).Path -NoLogo
    exit
}

function update {
    mise -C "$HOME/.dotfiles" run check
    if ($LASTEXITCODE) { return }
    if ((Read-Host 'Apply updates now? [y/N]') -eq 'y') {
        mise -C "$HOME/.dotfiles" run update
    }
}

# .SYNOPSIS
# ruff check --fix, then ruff format (default target: .)
function ruff-fmt {
    $targets = if ($args) { $args } else { '.' }
    ruff check --fix @targets
    if ($LASTEXITCODE -ne 0) { return }
    ruff format @targets
}

# .SYNOPSIS
# ruff check without fixes (default target: .)
function ruff-lint {
    $targets = if ($args) { $args } else { '.' }
    ruff check @targets
}

# .SYNOPSIS
# Render an emoji (via noto-emoji) or an image file as colored ASCII art
function emoji2ascii {
    param([Parameter(Mandatory)][string]$Emoji, [int]$Width = 40)
    $img = $Emoji
    if (-not (Test-Path -LiteralPath $Emoji)) {
        $img = Join-Path ([IO.Path]::GetTempPath()) 'emoji.png'
        $code = '{0:x}' -f [char]::ConvertToUtf32($Emoji, 0)
        Invoke-WebRequest "https://raw.githubusercontent.com/googlefonts/noto-emoji/main/png/128/emoji_u$code.png" -OutFile $img
    }
    ascii-image-converter $img -C -W $Width
}
