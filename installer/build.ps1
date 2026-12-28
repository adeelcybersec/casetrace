# Builds the installer from the last commit: installer\build\CaseTrace-Setup-<version>.exe
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
New-Item build -ItemType Directory -Force | Out-Null

function Invoke-Step([string]$Command) {
    cmd /c $Command
    if ($LASTEXITCODE -ne 0) { throw "This command failed: $Command" }
}

# Only committed files go in, so no .env, key or uploaded file can slip into the image.
Invoke-Step 'git -C .. archive --format=tar -o installer/build/source.tar HEAD'
Invoke-Step 'docker build -t casetrace:1.5 - < build\source.tar'
Invoke-Step 'docker tag postgres:16 casetrace-postgres:1.5'
Invoke-Step 'docker save -o build\images.tar casetrace:1.5 casetrace-postgres:1.5'

$compiler = "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe", "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe" |
    Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $compiler) { throw 'Install Inno Setup 6 first.' }
& $compiler /Q /Obuild CaseTrace.iss
if ($LASTEXITCODE -ne 0) { throw 'Inno Setup failed.' }
Get-Item build\*.exe
