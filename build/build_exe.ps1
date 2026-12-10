# Builds dist\BarrelClimber.exe (single file, no console window).
# Usage: powershell -ExecutionPolicy Bypass -File build\build_exe.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

python -m pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests failed - build aborted." }

python -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name BarrelClimber `
    --distpath "$root\dist" `
    --workpath "$root\build\work" `
    --specpath "$root\build" `
    "$root\main.py"
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }

Write-Host "Built: $root\dist\BarrelClimber.exe"
