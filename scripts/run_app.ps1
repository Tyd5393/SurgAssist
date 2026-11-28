$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $projectRoot
. "$projectRoot/.venv/Scripts/Activate.ps1"
& "$projectRoot/.venv/Scripts/python.exe" -u -m engine.app --open-browser @args
exit $LASTEXITCODE
