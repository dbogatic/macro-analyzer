[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$Python = (Get-Command python.exe -ErrorAction Stop).Source,
    [ValidatePattern('^([01]\d|2[0-3]):[0-5]\d$')]
    [string]$At = '17:00'
)
$ErrorActionPreference = 'Stop'
$name = 'Macro Analyzer Weekly Report'
$root = Split-Path -Parent $PSScriptRoot
if ((Get-TimeZone).Id -ne 'Central Standard Time') {
    throw 'Set Windows to US Central time before installing the Chicago schedule.'
}
$pythonw = Join-Path (Split-Path -Parent (Resolve-Path -LiteralPath $Python).Path) 'pythonw.exe'
if (-not (Test-Path -LiteralPath $pythonw -PathType Leaf)) {
    throw 'Select a Python environment with pythonw.exe.'
}
$now = Get-Date
$first = $now.Date.Add([TimeSpan]::ParseExact($At, 'hh\:mm', [cultureinfo]::InvariantCulture))
while ($first.DayOfWeek -ne 'Friday' -or $first -le $now) {
    $first = $first.AddDays(1)
}
$start = $first.ToString('yyyy-MM-dd')
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$arguments = "-m scripts.weekly_report --save --first-friday $start --at $At"
$action = New-ScheduledTaskAction -Execute $pythonw -Argument $arguments -WorkingDirectory $root
$weekly = New-ScheduledTaskTrigger -Weekly -DaysOfWeek Friday -At $first
$login = New-ScheduledTaskTrigger -AtLogOn -User $user
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited
$options = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Minutes 45) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 15)
if ($PSCmdlet.ShouldProcess($name, "Schedule Fridays from $start at $At Central and check for missed runs at sign-in")) {
    if (Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue) {
        throw 'This task already exists. Check its configuration before replacing it.'
    }
    Register-ScheduledTask -TaskName $name -Principal $principal -Trigger @($weekly, $login) -Settings $options -Action $action -Description 'Archive the latest due Macro Analyzer report in PostgreSQL. No AI calls.'
    Get-ScheduledTaskInfo -TaskName $name | Select-Object TaskName, NextRunTime
}
