# Keep Windows from idle-sleeping until a given local time, then release. Changes no settings:
# it holds ES_SYSTEM_REQUIRED for this process only (ends when the process ends). A closed lid still sleeps.
# Usage: powershell -NoProfile -File scripts\keep_awake_until.ps1 -Until "2026-12-07 07:15"
param([Parameter(Mandatory)][datetime]$Until)
Add-Type -Namespace Win -Name Power -MemberDefinition @'
[System.Runtime.InteropServices.DllImport("kernel32.dll")]
public static extern uint SetThreadExecutionState(uint flags);
'@
$ES_CONTINUOUS = [uint32]2147483648; $ES_SYSTEM_REQUIRED = [uint32]1
[Win.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null
while ((Get-Date) -lt $Until) { Start-Sleep -Seconds 60 }
[Win.Power]::SetThreadExecutionState($ES_CONTINUOUS) | Out-Null
