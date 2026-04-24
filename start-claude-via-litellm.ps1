$ErrorActionPreference = "Stop"

$env:ANTHROPIC_BASE_URL = "http://127.0.0.1:4001"
$env:ANTHROPIC_MODEL = "deepseek-v3.2"
$env:ANTHROPIC_SMALL_FAST_MODEL = "deepseek-v3.2"

Write-Host "ANTHROPIC_BASE_URL=$env:ANTHROPIC_BASE_URL" -ForegroundColor Cyan
Write-Host "ANTHROPIC_MODEL=$env:ANTHROPIC_MODEL" -ForegroundColor Cyan
Write-Host "ANTHROPIC_SMALL_FAST_MODEL=$env:ANTHROPIC_SMALL_FAST_MODEL" -ForegroundColor Cyan
Write-Host "Starting Claude Code..." -ForegroundColor Green

claude
