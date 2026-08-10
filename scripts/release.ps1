<#
.SYNOPSIS
    LanShare Release Packager - builds exe and creates distribution package (zip + folder).
.DESCRIPTION
    This script:
    1. Builds LanShare.exe via build.ps1 (if not present)
    2. Creates dist\LanShare-v{version}\ with exe + config + quick-start guide
    3. Zips it to dist\LanShare-v{version}.zip

    Usage: powershell -ExecutionPolicy Bypass -File scripts\release.ps1 [-Version "1.0.0"] [-SkipBuild]
#>

param(
    [string]$Version = "1.0.0",
    [switch]$SkipBuild = $false
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$DistDir = Join-Path $Root "dist"
$PackageName = "LanShare-v$Version"
$PackageDir = Join-Path $DistDir $PackageName
$ZipPath = Join-Path $DistDir "$PackageName.zip"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  LanShare Release v$Version"             -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# ---- Step 1: Build ----
if (-not $SkipBuild) {
    $ExePath = Join-Path $DistDir "LanShare.exe"
    if (-not (Test-Path $ExePath)) {
        Write-Host "[1/3] Building LanShare.exe ..." -ForegroundColor Yellow
        $BuildScript = Join-Path $Root "build.ps1"
        if (-not (Test-Path $BuildScript)) {
            Write-Error "build.ps1 not found in project root"
        }
        & $BuildScript
        Write-Host "Build complete" -ForegroundColor Green
    } else {
        Write-Host "[1/3] LanShare.exe exists, skipping build (use -SkipBuild to force skip)" -ForegroundColor DarkYellow
    }
} else {
    Write-Host "[1/3] Build skipped (-SkipBuild)" -ForegroundColor DarkYellow
}

# ---- Step 2: Create package ----
Write-Host "[2/3] Creating package directory ..." -ForegroundColor Yellow

if (Test-Path $PackageDir) {
    Remove-Item -Recurse -Force $PackageDir
}
if (Test-Path $ZipPath) {
    Remove-Item -Force $ZipPath
}

New-Item -ItemType Directory -Path $PackageDir -Force | Out-Null

$ExeSrc = Join-Path $DistDir "LanShare.exe"
$ConfigSrc = Join-Path $Root "shares.json"
$ReadmeSrc = Join-Path $Root "scripts\use_guide.txt"

$ok = $true
if (Test-Path $ExeSrc) {
    Copy-Item $ExeSrc (Join-Path $PackageDir "LanShare.exe")
    Write-Host "  [OK] LanShare.exe" -ForegroundColor Green
} else {
    Write-Host "  [ERR] LanShare.exe not found" -ForegroundColor Red
    $ok = $false
}

if (Test-Path $ConfigSrc) {
    Copy-Item $ConfigSrc (Join-Path $PackageDir "shares.json")
    Write-Host "  [OK] shares.json" -ForegroundColor Green
} else {
    Write-Host "  [WARN] shares.json not found" -ForegroundColor DarkYellow
}

if (Test-Path $ReadmeSrc) {
    Copy-Item $ReadmeSrc (Join-Path $PackageDir "使用说明.txt")
    Write-Host "  [OK] 使用说明.txt" -ForegroundColor Green
} else {
    Write-Host "  [WARN] 使用说明.txt not found" -ForegroundColor DarkYellow
}

if (-not $ok) {
    Write-Error "Package creation failed - missing required files"
}

Write-Host "Package directory: $PackageDir" -ForegroundColor Green

# ---- Step 3: Zip ----
Write-Host "[3/3] Creating zip archive ..." -ForegroundColor Yellow

Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($PackageDir, $ZipPath)

Write-Host "Zip archive: $ZipPath" -ForegroundColor Green
Write-Host ""

# ---- Done ----
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Release complete!"                       -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Extracted: $PackageDir" -ForegroundColor White
Write-Host "  Zip:       $ZipPath" -ForegroundColor White
Write-Host ""
Write-Host "Both artifacts are ready for distribution." -ForegroundColor Green