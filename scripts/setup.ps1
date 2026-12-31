# One-command setup on Windows.
#   powershell -ExecutionPolicy Bypass -File scripts\setup.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Have($name) { $null -ne (Get-Command $name -ErrorAction SilentlyContinue) }

Write-Host "==> Setting up wa_newyear"

$venvPy = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPy)) {
  if (Have uv) {
    uv venv --python 3.12 .venv
  } elseif (Have python) {
    python -m venv .venv
  } else {
    throw "Python 3.9+ is needed. Install it from https://www.python.org/downloads/ (or 'winget install astral-sh.uv') and run this again."
  }
}

if (Have uv) {
  uv pip install --python $venvPy -r requirements.txt
} else {
  & $venvPy -m pip install --upgrade pip
  & $venvPy -m pip install -r requirements.txt
}

Write-Host "==> Downloading the Chromium browser Playwright uses (one time, ~150 MB)"
& $venvPy -m playwright install chromium

Write-Host ""
Write-Host "Done. Next:"
Write-Host "  .\wa.cmd login                   # scan the QR once"
Write-Host "  .\wa.cmd prepare --limit 50      # draft wishes into wishes.xlsx"
Write-Host "  # review wishes.xlsx, set send=yes on the rows you want"
Write-Host "  .\wa.cmd send --in wishes.xlsx   # send the approved ones"
