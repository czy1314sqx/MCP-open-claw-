param(
  [Parameter(Mandatory = $true)]
  [string]$ApiKey
)

$ErrorActionPreference = "Stop"

if (-not $ApiKey.StartsWith("sk-")) {
  Write-Host "Warning: key does not start with 'sk-'. Please double-check." -ForegroundColor Yellow
}

[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", $ApiKey, "User")
$env:DASHSCOPE_API_KEY = $ApiKey

Write-Host "DASHSCOPE_API_KEY saved to user environment." -ForegroundColor Green
Write-Host "This script name is kept for compatibility. Use set-dashscope-key.ps1 next time." -ForegroundColor Cyan
