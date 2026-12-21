$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$runtime = Join-Path $project '.runtime'
$server = Get-ChildItem -LiteralPath (Join-Path $runtime 'llama') -Filter 'llama-server.exe' -Recurse | Select-Object -First 1
if (!$server) { throw 'Install the portable llama.cpp CPU runtime under .runtime/llama first; see README.' }
$model = Join-Path $runtime 'Qwen3-4B-Q4_K_M.gguf'
if (!(Test-Path -LiteralPath $model)) { throw 'Download the Qwen GGUF first; see README.' }
Start-Process -FilePath $server.FullName -ArgumentList @('-m', ('"'+$model+'"'), '--host', '127.0.0.1', '--port', '8081', '-c', '8192', '-t', '8', '-ngl', '0', '--parallel', '1', '--reasoning-budget', '0', '--jinja', '--alias', 'qwen3-4b-local') -WindowStyle Hidden -RedirectStandardOutput (Join-Path $runtime 'server.out.log') -RedirectStandardError (Join-Path $runtime 'server.err.log') -PassThru | Select-Object Id
