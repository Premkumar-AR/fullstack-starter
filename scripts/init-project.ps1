# Usage: .\scripts\init-project.ps1 "Studio North" --kind website --slug studio-north
$ErrorActionPreference = "Stop"
$scriptPath = Join-Path $PSScriptRoot "init-project.py"
if (Get-Command python -ErrorAction SilentlyContinue) {
    & python $scriptPath @args
} else {
    & py -3 $scriptPath @args
}
exit $LASTEXITCODE
