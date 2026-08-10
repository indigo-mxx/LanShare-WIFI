# Build LanShare.exe and create a desktop shortcut (UTF-8 BOM for Chinese paths).
# Run: Set-Location d:\html_for_download; powershell -ExecutionPolicy Bypass -File .\build.ps1

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

Write-Host "pip install (Flask + PyInstaller)..." -ForegroundColor Cyan
pip install -r requirements-build.txt -q
if ($LASTEXITCODE -ne 0) {
    throw "pip install failed with exit code $LASTEXITCODE"
}

$ExeName = "LanShare"
$DistExe = Join-Path $Root "dist\$ExeName.exe"

Write-Host "PyInstaller LanShare.spec (onefile, no console)..." -ForegroundColor Cyan
pyinstaller --noconfirm --clean LanShare.spec
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller failed with exit code $LASTEXITCODE"
}

if (-not (Test-Path $DistExe)) {
    Write-Error "Missing output: $DistExe"
}

$Desktop = [Environment]::GetFolderPath("Desktop")
$LinkPath = Join-Path $Desktop "LanShare.lnk"
$Shell = New-Object -ComObject WScript.Shell
$Sc = $Shell.CreateShortcut($LinkPath)
$Sc.TargetPath = $DistExe
$Sc.WorkingDirectory = (Split-Path $DistExe -Parent)
$Sc.Description = "LAN file share: pick files, start HTTP server for download"
$Sc.Save()

Write-Host ""
Write-Host "Done." -ForegroundColor Green
Write-Host "  EXE: $DistExe"
Write-Host "  Shortcut: $LinkPath"
Write-Host "  Tip: copy dist folder elsewhere; update shortcut Target if you move the exe."
