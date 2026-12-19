<#
.SYNOPSIS
  AUDIOFORGE start script (Windows PowerShell 5.1+ / PowerShell 7).
.EXAMPLE
  .\run.ps1                       # set up (first run) and start the dashboard at http://127.0.0.1:8765
  .\run.ps1 -Mode demo            # produce the five acceptance outputs
  .\run.ps1 -Mode produce -Engine ambient -Preset ocean_shore -Duration 600 -Seed 7
  .\run.ps1 -Mode produce -Brief benchmarks\acceptance.json   # any single-brief JSON file
  .\run.ps1 -Mode improve -Cycles 1
  .\run.ps1 -Mode test
  .\run.ps1 -Mode status
#>
param(
  [ValidateSet("dashboard", "demo", "produce", "improve", "test", "status")] [string]$Mode = "dashboard",
  [string]$Engine = "ambient", [string]$Preset = "", [string]$Style = "", [string]$Brief = "",
  [double]$Duration = 60, [int]$Seed = 1, [int]$Variations = 3, [int]$Cycles = 1, [int]$Port = 8765
)
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $py)) {
  Write-Host "First run: creating a local virtual environment in .venv (no global installs)..."
  # `py -3` picks the newest Python, which may be a pre-release without NumPy/SciPy wheels.
  # Use the first stable 3.11-3.13 the launcher knows; fall back to `python` otherwise.
  # (`py -0p` lists installed runtimes on stdout; probing with `py -3.x` would write to stderr,
  # which PowerShell 5.1 turns into a terminating error under ErrorActionPreference=Stop.)
  $ver = $null
  if (Get-Command py -ErrorAction SilentlyContinue) {
    $installed = (& py -0p) -join "`n"
    foreach ($v in "3.12", "3.13", "3.11") { if ($installed -match "-V:$([regex]::Escape($v))\s") { $ver = $v; break } }
  }
  if ($ver) { & py "-$ver" -m venv .venv } else { & python -m venv .venv }
  & $py -m pip install --disable-pip-version-check -q -r requirements.txt -r requirements-dev.txt
}
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
  Write-Warning "FFmpeg not found on PATH: WAV, MIDI and artwork still work; MP3 and video are skipped."
}

switch ($Mode) {
  "dashboard" {
    $pidFile = Join-Path $PSScriptRoot "logs\dashboard.pid"
    if (Test-Path $pidFile) { Write-Host "Dashboard already running (PID $(Get-Content $pidFile)). Use .\stop.ps1 first."; exit 0 }
    New-Item -ItemType Directory -Force -Path logs | Out-Null
    $p = Start-Process -FilePath $py -ArgumentList "-m", "app.cli", "dashboard", "--port", $Port `
         -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru `
         -RedirectStandardOutput "logs\dashboard.out" -RedirectStandardError "logs\dashboard.err"
    $up = $false
    for ($i = 0; $i -lt 30 -and -not $up; $i++) {  # up to ~15 s: slow laptops need more than 2 s
      Start-Sleep -Milliseconds 500
      try { Invoke-RestMethod "http://127.0.0.1:$Port/api/health" | Out-Null; $up = $true } catch {}
    }
    if ($up) { Write-Host "Dashboard running: http://127.0.0.1:$Port  (PID $($p.Id)). Stop with .\stop.ps1" }
    else { Write-Warning "Dashboard did not answer within 15 s; see logs\dashboard.err" }
  }
  "demo"    { & $py -m app.cli demo }
  "produce" {
    if ($Brief) { & $py -m app.cli produce --brief $Brief }
    else {
      $args2 = @("-m", "app.cli", "produce", "--engine", $Engine, "--duration", $Duration, "--seed", $Seed, "--variations", $Variations)
      if ($Preset) { $args2 += @("--preset", $Preset) }
      if ($Style)  { $args2 += @("--style", $Style) }
      & $py @args2
    }
  }
  "improve" { & $py -m app.cli improve --cycles $Cycles }
  "test"    { & $py -m pytest }
  "status"  { & $py -m app.cli status }
}
