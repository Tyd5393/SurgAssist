# Run from any directory; arguments are forwarded to the Python entry point.
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
& "$projectRoot/.venv/Scripts/python.exe" -m engine.demo @args
exit $LASTEXITCODE
