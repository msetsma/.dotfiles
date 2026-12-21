# Register the "Glance" scheduled task: start at logon, and relaunch within a
# minute if Glance has died. Safe to re-run.
$ErrorActionPreference = 'Stop'

$user = "$env:USERDOMAIN\$env:USERNAME"
$launcher = Join-Path $PSScriptRoot 'run-glance.vbs'

$action = New-ScheduledTaskAction -Execute 'wscript.exe' -Argument "`"$launcher`""
$triggers = @(
    New-ScheduledTaskTrigger -AtLogOn -User $user
    # While Glance runs, the repeat is ignored (IgnoreNew).
    New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)
)
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit 0 `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited

Register-ScheduledTask -TaskName 'Glance' -Action $action -Trigger $triggers `
    -Settings $settings -Principal $principal -Force | Out-Null
