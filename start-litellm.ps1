$ErrorActionPreference = "Stop"

if ([string]::IsNullOrWhiteSpace($env:DASHSCOPE_API_KEY)) {
  Write-Host "DASHSCOPE_API_KEY is empty in current shell." -ForegroundColor Yellow
  Write-Host "Run this first: `$env:DASHSCOPE_API_KEY='your_key_here'" -ForegroundColor Yellow
  exit 1
}

$configPath = Join-Path $PSScriptRoot "config.yaml"
if (-not (Test-Path -LiteralPath $configPath)) {
  Write-Error "config.yaml not found: $configPath"
  exit 1
}

# Some environments set DEBUG=release, which breaks litellm CLI bool parsing.
if ($env:DEBUG -eq "release") {
  Remove-Item Env:DEBUG -ErrorAction SilentlyContinue
}

Write-Host "Starting LiteLLM proxy on http://127.0.0.1:4001 ..." -ForegroundColor Cyan
litellm -c $configPath --host 127.0.0.1 --port 4001 --detailed_debug
