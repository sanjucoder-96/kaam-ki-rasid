param(
    [int]$Port = 8000
)

$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$backendDir = Join-Path $projectRoot 'backend'
$envFile = Join-Path $projectRoot '.env'

if (!(Test-Path (Join-Path $backendDir 'app\main.py'))) {
    throw "Backend entry point not found: $backendDir"
}

if (Test-Path $envFile) {
    foreach ($line in Get-Content $envFile) {
        if ($line -match '^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$') {
            $name = $matches[1]
            $value = $matches[2]
            if (($value.StartsWith('"') -and $value.EndsWith('"')) -or
                ($value.StartsWith("'") -and $value.EndsWith("'"))) {
                $value = $value.Substring(1, $value.Length - 2)
            }
            [Environment]::SetEnvironmentVariable($name, $value, 'Process')
        }
    }
}

$baseUrl = "http://127.0.0.1:$Port"
try {
    $health = Invoke-RestMethod -Uri "$baseUrl/api/health" -TimeoutSec 2
    if ($health.ok) {
        Write-Output "Kaam Ki Rasid is already running at $baseUrl"
        Start-Process $baseUrl
        exit 0
    }
} catch {
    # No healthy server is listening yet; start one below.
}

$listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if ($listener) {
    throw "Port $Port is already in use by process $($listener[0].OwningProcess), but it did not return a healthy app response."
}

$python = Get-Command python -ErrorAction SilentlyContinue
if (!$python) {
    throw 'Python was not found on PATH. Install Python and try again.'
}

Write-Output "Opening Kaam Ki Rasid at $baseUrl. Press Ctrl+C in this window to stop the server."
Start-Process $baseUrl
Push-Location $backendDir
try {
    & $python.Source -m uvicorn app.main:app --host 127.0.0.1 --port $Port
    if ($LASTEXITCODE -ne 0) {
        throw "Backend stopped with exit code $LASTEXITCODE."
    }
} finally {
    Pop-Location
}
