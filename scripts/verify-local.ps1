$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $project
$deadline = (Get-Date).AddMinutes(60)
while (!(Test-Path -LiteralPath 'reports/model-integrity.json')) {
    if ((Get-Date) -gt $deadline) { throw 'Model download did not finish within the verification window.' }
    Start-Sleep -Seconds 5
}
& "$PSScriptRoot/start-local.ps1"
$ready = $false
for ($attempt=0; $attempt -lt 60; $attempt++) {
    try {
        $response = Invoke-WebRequest -Uri 'http://127.0.0.1:8081/health' -TimeoutSec 5
        if ($response.StatusCode -eq 200) { $ready=$true; break }
    } catch { Start-Sleep -Seconds 2 }
}
if (!$ready) { throw 'Local model server failed readiness checks. Inspect .runtime/server.err.log.' }
& '.\.venv\Scripts\python.exe' '-u' 'scripts/smoke-model.py'
if ($LASTEXITCODE -ne 0) { throw 'Local model smoke run failed.' }
