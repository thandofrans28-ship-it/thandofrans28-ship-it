<# Stops the AUDIOFORGE dashboard and its job worker. Safe to run when nothing is running. #>
$ErrorActionPreference = "Continue"
Set-Location -Path $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$pidFile = Join-Path $PSScriptRoot "logs\dashboard.pid"
if (Test-Path $py) { & $py -m app.cli stop }
if (Test-Path $pidFile) {
  $procId = [int](Get-Content $pidFile)
  Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
  Remove-Item $pidFile -ErrorAction SilentlyContinue
  Write-Host "Stopped PID $procId"
}
# Also stop any CLI production/improvement started from this folder
Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" |
  Where-Object { $_.CommandLine -like "*app.cli*" -and $_.ExecutablePath -like "$PSScriptRoot*" } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue; Write-Host "Stopped job PID $($_.ProcessId)" }
Write-Host "AUDIOFORGE stopped."
