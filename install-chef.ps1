param([switch]$Preview, [switch]$Apply)
$ErrorActionPreference = 'Stop'
if ($Preview -and $Apply) { throw 'Choose Preview or Apply' }
if (-not (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'tools/installer_launcher.py') -PathType Leaf) -or
    -not (Test-Path -LiteralPath (Join-Path $PSScriptRoot 'tools/smart_install.py') -PathType Leaf)) {
    throw 'Extract the complete, reviewed CHEF package before opening the launcher.'
}
Set-Location -LiteralPath $PSScriptRoot
if (-not $Preview -and -not $Apply) {
    $Apply = (Read-Host 'Install CHEF and required dependencies from this reviewed folder? [y/N]') -match '^(y|yes)$'
}
function Update-ProcessPath {
    $entries = @($env:Path -split ';' | Where-Object { $_ })
    foreach ($scope in @('Machine', 'User')) {
        foreach ($entry in ([Environment]::GetEnvironmentVariable('Path', $scope) -split ';')) {
            if (-not $entry) { continue }
            $expanded = [Environment]::ExpandEnvironmentVariables($entry.Trim().Trim('"'))
            if ($expanded -match '^(?:[A-Za-z]:\\|\\\\)' -and $entries -notcontains $expanded) {
                $entries += $expanded
            }
        }
    }
    $env:Path = $entries -join ';'
}
function Test-Python($Candidate) {
    try {
        $output = & $Candidate -I -B -c 'import ssl,sys; print(''CHEF_PYTHON_READY'') if sys.version_info >= (3,11) else sys.exit(1)' 2>$null
        return ($LASTEXITCODE -eq 0 -and @($output).Count -eq 1 -and $output -ceq 'CHEF_PYTHON_READY')
    } catch {
        return $false
    }
}
function Find-Python {
    foreach ($name in @('python3.13','python','python3','python3.12','python3.11')) {
        $cmd = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($cmd -and $cmd.Source -notlike '*\WindowsApps\*' -and (Test-Python $cmd.Source)) {
            return $cmd.Source
        }
    }
    foreach ($base in @("$env:LOCALAPPDATA\Programs\Python", "$env:ProgramFiles")) {
        foreach ($version in @('Python313','Python312','Python311')) {
            $candidate = Join-Path (Join-Path $base $version) 'python.exe'
            if ((Test-Path -LiteralPath $candidate -PathType Leaf) -and (Test-Python $candidate)) {
                return $candidate
            }
        }
    }
    return $null
}
Update-ProcessPath
$python = Find-Python
if (-not $python) {
    if (-not $Apply) { Write-Host 'Python 3.11+ with TLS support required. Preview made no package changes.'; exit 1 }
    $winget = Get-Command winget -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if (-not $winget) { Write-Host 'Install Python 3.11+ from an approved provider first.'; exit 1 }
    [Console]::Error.WriteLine('[CHEF] installing Python')
    & $winget.Source install --id Python.Python.3.13 --exact --source winget --scope user --accept-source-agreements --accept-package-agreements *> $null
    if ($LASTEXITCODE -ne 0) { Write-Host 'Python install failed. Install Python 3.11+ for your account from an approved provider, then try again.'; exit 1 }
    Update-ProcessPath
    $python = Find-Python
    if (-not $python) { Write-Host 'Python bootstrap verification failed. Verify that Python 3.11+ with TLS support is available, then relaunch.'; exit 1 }
}
# Single quotes inside the Python code survive Windows PowerShell 5.1 argument passing.
if ($Apply) {
    & $python -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module(''tools.installer_launcher'',run_name=''__main__'')' $PSScriptRoot --versions-root (Join-Path $HOME '.aka-chef-installers') -- --apply --install-dependencies --profile core
} else {
    & $python -I -B -c 'import runpy,sys;sys.path.insert(0,sys.argv.pop(1));runpy.run_module(''tools.smart_install'',run_name=''__main__'')' $PSScriptRoot --profile core
}
exit $LASTEXITCODE
