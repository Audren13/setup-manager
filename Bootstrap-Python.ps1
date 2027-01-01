<#
.SYNOPSIS
    Minimal Windows Python bootstrapper that hands off to setup_manager.py.
    Always executed from inside setup_manager/ (both in dev workspaces and bundles).
#>
[CmdletBinding()]
param([string]$DefaultTargetRoot = (Split-Path -Parent $PSScriptRoot))
$ErrorActionPreference = "Stop"
$WorkspaceRoot = Split-Path -Parent $PSScriptRoot

function Test-RealPython {
    $prev = $ErrorActionPreference; $ErrorActionPreference = "Continue"
    try {
        $out = & python -c "import sys; print(sys.version)" 2>$null
        return ($LASTEXITCODE -eq 0 -and -not [string]::IsNullOrWhiteSpace($out))
    } catch { return $false } finally { $ErrorActionPreference = $prev }
}

if (-not (Test-RealPython)) {
    Write-Host "No real Python installation detected." -ForegroundColor Yellow
    winget search --id Python.Python. --source winget
    $ver = Read-Host "Python version to install (e.g. 3.13) [default: 3.13]"
    if ([string]::IsNullOrWhiteSpace($ver)) { $ver = "3.13" }
    $sc = Read-Host "Install scope: [U]ser or [M]achine [default: U]"
    $wScope = if ($sc -match "^[Mm]") { "machine" } else { "user" }
    $parts = $ver.Trim().Split(".")
    $pkgId = "Python.Python.$($parts[0]).$($parts[1])"
    $wArgs = @("install","--id",$pkgId,"-e","--source","winget","--scope",$wScope,"--silent","--accept-package-agreements","--accept-source-agreements")
    if ($parts.Count -ge 3) { $wArgs += @("--version", $ver.Trim()) }
    & winget @wArgs
    if ($LASTEXITCODE -ne 0) { throw "winget failed to install $pkgId" }
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","User") + ";" + [System.Environment]::GetEnvironmentVariable("Path","Machine")
}

Write-Host "[OK] Active Python: $(& python --version 2>&1)" -ForegroundColor Green
$sm = Join-Path $PSScriptRoot "setup_manager.py"
if (Test-Path $sm) {
    $go = Read-Host "Launch setup_manager.py now? [Y/n] [default: Y]"
    if ([string]::IsNullOrWhiteSpace($go) -or $go -match "^[Yy]") {
        $tr = Read-Host "Target workspace root [default: $DefaultTargetRoot]"
        if ([string]::IsNullOrWhiteSpace($tr)) { $tr = $DefaultTargetRoot }
        $manifestPath = Join-Path $WorkspaceRoot "bundle.manifest.json"
        $unatt = if (Test-Path $manifestPath) { Read-Host "Use unattended bundle.manifest.json settings? [Y/n] [default: Y]" } else { "n" }
        $pyArgs = @($sm, "--target-root", $tr, "--bundle-root", $WorkspaceRoot)
        if ([string]::IsNullOrWhiteSpace($unatt) -or $unatt -match "^[Yy]") {
            $pyArgs += "--unattended"
        } else {
            $pol = Read-Host "Existing tool policy [skip/ask/force] [default: skip]"
            if ([string]::IsNullOrWhiteSpace($pol)) { $pol = "skip" }
            $pyArgs += @("--existing-policy", $pol, "--init-git")
        }
        & python @pyArgs
    }
}
