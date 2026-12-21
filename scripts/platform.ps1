#requires -Version 7.3
param([Parameter(Mandatory)][string]$Task)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
Set-Location "$PSScriptRoot/.."

switch ($Task) {
    'preview' { mise exec -- dotter --dry-run --noconfirm }
    'deploy' { mise exec -- dotter deploy }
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
        if (!(Get-Command coreutils -ErrorAction Ignore)) {
            mise exec -- cargo install coreutils --features windows
        }
        if (Test-Path windows/uv-tools.txt) {
            foreach ($tool in Get-Content windows/uv-tools.txt) {
                if ($tool.Trim()) { mise exec -- uv tool install $tool }
            }
        }
    }
    'platform-check' { scoop update; scoop status }
    'platform-list' { scoop list }
    'platform-update' { scoop update; scoop update --all }
    'firefox-autoconfig' { & ./windows/firefox/install-autoconfig.ps1 }
    default { throw "Unsupported Windows task $Task" }
}
