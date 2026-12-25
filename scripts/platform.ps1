#requires -Version 7.3
param([Parameter(Mandatory)][string]$Task)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location "$PSScriptRoot/.."

# Host-only dotfiles live in mise.<hostname>.toml. -E loads that file when it exists.
$dot = @('-E', [Environment]::MachineName.ToLowerInvariant(), 'dotfiles')

switch ($Task) {
    'preview' {
        # status --missing exits 1 when anything is pending. Templates are rendered to compare.
        $PSNativeCommandUseErrorActionPreference = $false
        $null = mise @dot status --missing 2>&1
        if ($LASTEXITCODE -eq 0) { 'Nothing pending: every dotfile is deployed.'; break }
        $PSNativeCommandUseErrorActionPreference = $true
        # diff names every pending entry; status is the fallback for a state diff cannot show
        $pending = mise @dot diff
        if ($pending) { 'Pending dotfile changes:'; $pending } else { mise @dot status }
    }
    'deploy' { mise @dot apply --yes }
    'packages' {
        $manifest = Get-Content -Raw windows/scoop.json | ConvertFrom-Json
        $root = $env:SCOOP ?? "$HOME\scoop"
        foreach ($bucket in $manifest.buckets) {
            if (!(Test-Path "$root/buckets/$($bucket.Name)")) {
                scoop bucket add $bucket.Name $bucket.Source
                if ($LASTEXITCODE) { throw "Cannot add $($bucket.Name)" }
            }
        }
        foreach ($app in $manifest.apps) {
            if (!(Test-Path "$root/apps/$($app.Name)/current")) {
                scoop install "$($app.Source)/$($app.Name)"
                if (!(Test-Path "$root/apps/$($app.Name)/current")) {
                    throw "Cannot install $($app.Name)"
                }
            }
        }
        [Environment]::SetEnvironmentVariable('XDG_CONFIG_HOME', "$HOME\.config", 'User')
    }
    'extras' {
        $data = $env:MISE_DATA_DIR ?? "$env:LOCALAPPDATA\mise"
        # Only mise's minor-version links (3.14 -> 3.14.x), which survive a patch upgrade.
        # The shims folder is left out: through it uv records the patch-version folder.
        $dirs = @(Get-ChildItem "$data/installs/python" -Directory |
            Where-Object Name -Match '^3\.\d+$' | Sort-Object { [version]$_.Name } -Descending |
            Select-Object -ExpandProperty FullName)
        $env:UV_CONFIG_FILE = "$HOME\.config\uv\uv.toml"
        $env:UV_PYTHON_SEARCH_PATH = $dirs -join ';'
        foreach ($key in 'UV_CONFIG_FILE','UV_PYTHON_SEARCH_PATH') {
            [Environment]::SetEnvironmentVariable($key, (Get-Item "Env:$key").Value, 'User')
        }
        if (Test-Path windows/uv-tools.txt) {
            foreach ($tool in Get-Content windows/uv-tools.txt) {
                if ($tool.Trim()) { mise exec -- uv tool install $tool }
            }
        }
        mise run path-apply
    }
    'platform-list' { scoop list }
    'firefox-autoconfig' { & ./windows/firefox/install-autoconfig.ps1 }
    default { throw "Unsupported Windows task $Task" }
}
