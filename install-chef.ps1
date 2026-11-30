param([switch]$Preview, [switch]$Apply)
$ErrorActionPreference = 'Stop'
if ($Preview -and $Apply) { throw 'Choose Preview or Apply' }
Set-Location -LiteralPath $PSScriptRoot
if (-not $Preview -and -not $Apply) {
    $Apply = (Read-Host 'Install CHEF and required dependencies from this reviewed folder? [y/N]') -match '^(y|yes)$'
}
function Find-Python {
    foreach ($name in @('python3.13','python3.12','python3.11','python','python3')) {
        $cmd = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($cmd -and $cmd.Source -notlike '*\WindowsApps\*') {
            & $cmd.Source -I -c 'import sys; sys.exit(sys.version_info < (3,11))' 2>$null
            if ($LASTEXITCODE -eq 0) { return $cmd.Source }
        }
    }
    foreach ($base in @("$env:LOCALAPPDATA\Programs\Python", "$env:ProgramFiles")) {
        foreach ($version in @('Python313','Python312','Python311')) {
            $candidate = Join-Path (Join-Path $base $version) 'python.exe'
            if (Test-Path -LiteralPath $candidate -PathType Leaf) {
                & $candidate -I -c 'import sys; sys.exit(sys.version_info < (3,11))' 2>$null
                if ($LASTEXITCODE -eq 0) { return $candidate }
            }
        }
    }
    return $null
}
$python = Find-Python
if (-not $python) {
    if (-not $Apply) { Write-Host 'Python 3.11+ required; preview made no package changes.'; exit 1 }
    $winget = Get-Command winget -CommandType Application -ErrorAction SilentlyContinue
    if (-not $winget) { Write-Host 'Install Python from an approved provider first.'; exit 1 }
    & $winget.Source install --id Python.Python.3.13 --exact --source winget --accept-source-agreements --accept-package-agreements
    if ($LASTEXITCODE -ne 0) { exit 1 }
    $python = Find-Python
    if (-not $python) { Write-Host 'Python bootstrap verification failed; reopen launcher.'; exit 1 }
}
if ($Apply) {
    & $python -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module("tools.installer_launcher",run_name="__main__")' $PSScriptRoot --versions-root (Join-Path $HOME '.aka-chef-installers') -- --apply --install-dependencies --profile core
} else {
    & $python -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module("tools.smart_install",run_name="__main__")' $PSScriptRoot --profile core
}
exit $LASTEXITCODE
