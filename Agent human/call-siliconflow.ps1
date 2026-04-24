param(
    [string]$ApiKey = $env:SILICONFLOW_API_KEY,
    [string]$Model = "Pro/zai-org/GLM-4.7",
    [string]$Prompt = "你好",
    [int]$MaxTokens = 64,
    [switch]$UseMessagesApi
)

if (-not $ApiKey) {
    Write-Error "Missing API key. Set SILICONFLOW_API_KEY or pass -ApiKey."
    exit 1
}

$headers = @{
    "Authorization" = "Bearer $ApiKey"
    "Content-Type"  = "application/json"
}

if ($UseMessagesApi) {
    $uri = "https://api.siliconflow.cn/v1/messages"
    $body = @{
        model      = $Model
        max_tokens = $MaxTokens
        messages   = @(
            @{
                role    = "user"
                content = $Prompt
            }
        )
    } | ConvertTo-Json -Depth 6
} else {
    $uri = "https://api.siliconflow.cn/v1/chat/completions"
    $body = @{
        model      = $Model
        messages   = @(
            @{
                role    = "user"
                content = $Prompt
            }
        )
        max_tokens = $MaxTokens
        stream     = $false
    } | ConvertTo-Json -Depth 6
}

try {
    $resp = Invoke-RestMethod -Method Post -Uri $uri -Headers $headers -Body $body
    if ($UseMessagesApi) {
        $textParts = @($resp.content | Where-Object { $_.type -eq "text" } | ForEach-Object { $_.text })
        if ($textParts.Count -gt 0) {
            $textParts -join "`n"
        } else {
            $resp | ConvertTo-Json -Depth 10
        }
    } else {
        $msg = $resp.choices[0].message
        if ($msg.content) {
            $msg.content
        } else {
            $resp | ConvertTo-Json -Depth 10
        }
    }
} catch {
    Write-Host "Request failed." -ForegroundColor Red
    if ($_.Exception.Response) {
        $statusCode = [int]$_.Exception.Response.StatusCode
        Write-Host "HTTP Status: $statusCode" -ForegroundColor Yellow
    }
    Write-Host $_.Exception.Message -ForegroundColor Yellow
    exit 1
}

