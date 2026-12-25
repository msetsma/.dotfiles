# Tool init: starship, carapace, vivid LS_COLORS, PSReadLine options.
#
# Init scripts are generated once into ~/.cache/powershell instead of on every
# startup. After upgrading one of these tools run `rld -Regen`.
# mise is absent on purpose: `mise run path-apply` puts the tool folders on the user PATH.

$PowerShellCacheDir = Join-Path $HOME '.cache/powershell'
$null = New-Item -ItemType Directory -Force $PowerShellCacheDir

$vendorGenerators = [ordered]@{
    # starship writes its own resolved path into the script. That can be a version folder,
    # which the next upgrade deletes, so point it at mise's global link, which moves with
    # upgrades. The prompt runs it every time, so not the shim: that starts mise first.
    starship = {
        $exe = Join-Path ($env:MISE_DATA_DIR ?? "$env:LOCALAPPDATA\mise") 'installs\aqua-starship-starship\global\starship.exe'
        if (-not (Test-Path $exe)) { $exe = (Get-Command starship -CommandType Application | Select-Object -First 1).Source }
        (starship init powershell --print-full-init) -replace '[A-Za-z]:\\[^''"]*\\starship\.exe', $exe.Replace('$', '$$')
    }
    carapace = { carapace _carapace powershell }
    vivid    = { "`$env:LS_COLORS = '$((vivid generate catppuccin-mocha).Trim())'" }
}

foreach ($tool in $vendorGenerators.Keys) {
    if (-not (Get-Command $tool -CommandType Application -ErrorAction SilentlyContinue)) { continue }
    $target = Join-Path $PowerShellCacheDir "$tool.ps1"
    if (-not (Test-Path $target)) {
        & $vendorGenerators[$tool] | Out-String | Set-Content -Path $target -Encoding utf8
    }
    . $target
}
Remove-Variable tool, target, vendorGenerators -ErrorAction SilentlyContinue

if (Get-Module PSReadLine) {
    Set-PSReadLineOption -EditMode Emacs -BellStyle None -HistoryNoDuplicates `
        -MaximumHistoryCount 50000 -HistorySearchCursorMovesToEnd
    # Predictions need a real console; they throw when output is redirected
    if (-not [Console]::IsOutputRedirected) {
        Set-PSReadLineOption -PredictionSource History -PredictionViewStyle InlineView
    }
    # Leading space keeps a command out of history, like zsh HIST_IGNORE_SPACE
    Set-PSReadLineOption -AddToHistoryHandler {
        param([string]$line)
        -not $line.StartsWith(' ')
    }
}
