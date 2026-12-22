# One-command installer for Windows PowerShell.
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$python = $null
foreach ($candidate in @("py -3", "python", "python3")) {
  try {
    if ($candidate -eq "py -3") {
      & py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)" | Out-Null
      if ($LASTEXITCODE -eq 0) { $python = "py -3"; break }
    } else {
      & $candidate -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)" | Out-Null
      if ($LASTEXITCODE -eq 0) { $python = $candidate; break }
    }
  } catch {
    continue
  }
}

if (-not $python) {
  Write-Error "Python 3.9+ is required. Or run: npx flutter-offline-skill"
}

if ($python -eq "py -3") {
  & py -3 "$Root\install.py" @args
} else {
  & $python "$Root\install.py" @args
}
exit $LASTEXITCODE
