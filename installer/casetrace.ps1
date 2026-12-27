# Sets up and controls the installed application. The shortcuts in the Start menu call this file.
param([ValidateSet('install', 'open', 'admin', 'emails', 'stop', 'uninstall')][string]$Action = 'open')

$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$Address = 'http://localhost:8001'

function Invoke-Docker {
    & docker @args
    if ($LASTEXITCODE -ne 0) { throw "This command failed: docker $args" }
}

function Test-Docker {
    # cmd hides the error text, because PowerShell 5.1 would treat it as an error of this script.
    cmd /c 'docker info >nul 2>&1'
    return $LASTEXITCODE -eq 0
}

function Start-Docker {
    if (Test-Docker) { return }
    Write-Host 'Starting Docker Desktop. This can take some minutes.'
    Start-Process (Join-Path $env:ProgramFiles 'Docker\Docker\Docker Desktop.exe')
    for ($i = 0; $i -lt 60; $i++) {
        Start-Sleep 5
        if (Test-Docker) { return }
    }
    throw 'Docker Desktop did not start. Open it yourself, then try again.'
}

function New-Secret {
    $bytes = New-Object byte[] 32
    $random = [Security.Cryptography.RandomNumberGenerator]::Create()
    $random.GetBytes($bytes)
    return [BitConverter]::ToString($bytes).Replace('-', '')
}

function Install-App {
    # Keep an old .env. The database only opens with the password that is in it.
    if (-not (Test-Path .env)) {
        $lines = "DJANGO_SECRET_KEY=$(New-Secret)", "POSTGRES_PASSWORD=$(New-Secret)"
        Set-Content .env $lines -Encoding ascii
    }
    Invoke-Docker load -i images.tar
    Invoke-Docker compose run --rm web python manage.py migrate --noinput
    Invoke-Docker compose run --rm web python manage.py createcachetable
    & docker compose run --rm web test -f /data/signing_key.pem
    if ($LASTEXITCODE -ne 0) {
        Invoke-Docker compose run --rm web python manage.py make_signing_key |
            Tee-Object signing_key_fingerprint.txt
    }
    Start-App
}

function Start-App {
    Invoke-Docker compose up -d
    for ($i = 0; $i -lt 30; $i++) {
        try {
            Invoke-WebRequest $Address -UseBasicParsing -TimeoutSec 5 | Out-Null
            return
        } catch [Net.WebException] { Start-Sleep 2 }
    }
    throw "CaseTrace does not answer at $Address."
}

try {
    if ($Action -eq 'install') { Start-Transcript install.log | Out-Null }
    Start-Docker
    switch ($Action) {
        'install' { Install-App }
        'open' { Start-App; Start-Process $Address }
        'admin' {
            Start-App
            Invoke-Docker compose exec web python manage.py createsuperuser
            Read-Host 'Press Enter to close'
        }
        'emails' {
            Write-Host 'Emails appear here, because no mail server is set. Close the window to stop.'
            Invoke-Docker compose logs --no-log-prefix --follow --tail 200 web
        }
        'stop' { Invoke-Docker compose stop }
        # The volumes stay, so the cases are still there after a new installation.
        'uninstall' { Invoke-Docker compose down }
    }
} catch {
    Write-Host "ERROR: $_" -ForegroundColor Red
    if ($Action -notin 'install', 'uninstall') { Read-Host 'Press Enter to close' }
    exit 1
} finally {
    if ($Action -eq 'install') { Stop-Transcript | Out-Null }
}
