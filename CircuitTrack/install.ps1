param(
    [switch]$DevelopmentTools
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path

Push-Location (Join-Path $ProjectRoot "backend")
try {
    py -m venv .venv
    $Python = Join-Path (Get-Location) ".venv\Scripts\python.exe"
    $Requirements = if ($DevelopmentTools) { "requirements-dev.txt" } else { "requirements.txt" }
    & $Python -m pip install -r $Requirements
    & $Python -m app.seed
}
finally {
    Pop-Location
}

Push-Location (Join-Path $ProjectRoot "frontend")
try {
    npm ci
    npm run build
}
finally {
    Pop-Location
}

Write-Host ""
Write-Host "CircuitTrack installation completed successfully." -ForegroundColor Green
Write-Host "See README.md for the two commands used to start the application."
