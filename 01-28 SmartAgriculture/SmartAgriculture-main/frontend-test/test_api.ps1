# 配置测试参数
$BASE_URL = 'http://localhost:54311/api/sensordata/history'
$GREENHOUSE_ID = 1

# 获取当前时间
$now = Get-Date
# 设置开始时间为当前时间前1小时
$start_date = $now.AddHours(-1).ToString('yyyy-MM-dd HH:mm')
# 设置结束时间为当前时间后1小时（超过数据库最新时间）
$end_date = $now.AddHours(1).ToString('yyyy-MM-dd HH:mm')

# 测试请求数据
$test_data = @{
    greenhouse_id = $GREENHOUSE_ID
    start_date = $start_date
    end_date = $end_date
    show_predict = $true
    smooth_method = 'median'
}

Write-Host "=== 测试历史数据API ===" -ForegroundColor Green
Write-Host "请求URL: $BASE_URL"
Write-Host "大棚ID: $GREENHOUSE_ID"
Write-Host "开始时间: $start_date"
Write-Host "结束时间: $end_date"
Write-Host "请求数据: "
Write-Host (ConvertTo-Json $test_data)

# 使用Invoke-RestMethod发送请求
try {
    $response = Invoke-RestMethod -Uri $BASE_URL -Method POST -Body (ConvertTo-Json $test_data) -ContentType 'application/json' -TimeoutSec 30
    
    Write-Host "\n=== 响应结果 ===" -ForegroundColor Green
    Write-Host "状态码: 200"
    Write-Host "响应内容: "
    Write-Host (ConvertTo-Json $response -Depth 5)
    
    Write-Host "\n=== 测试通过 ===" -ForegroundColor Green
    Write-Host "成功调用历史数据API"
} catch {
    Write-Host "\n=== 测试失败 ===" -ForegroundColor Red
    Write-Host "错误信息: $($_.Exception.Message)"
    
    if ($_.Exception.Response) {
        $statusCode = $_.Exception.Response.StatusCode.value__
        $statusDescription = $_.Exception.Response.StatusDescription
        Write-Host "HTTP状态码: $statusCode - $statusDescription"
        
        # 尝试读取响应内容
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        $responseBody = $reader.ReadToEnd()
        $reader.Close()
        Write-Host "响应内容: $responseBody"
    }
}