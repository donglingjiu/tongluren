# verify_all.ps1 v2 —— 一键全链路验证（服务未运行时友好提前退出）
$base = "http://127.0.0.1:8000"
$pass = 0; $fail = 0; $h = $null; $list = $null

function Check($name, $cond, $detail) {
  if ($cond) { Write-Host ("[PASS] " + $name + "   " + $detail) -ForegroundColor Green; $script:pass++ }
  else { Write-Host ("[FAIL] " + $name + "   " + $detail) -ForegroundColor Red; $script:fail++ }
}

try {
  $hz = Invoke-RestMethod "$base/healthz" -TimeoutSec 5
  Check "1.healthz" $hz.ok ("key_loaded=$($hz.key_loaded)")
} catch {
  Write-Host ""
  Write-Warning "服务未运行（8000端口无监听）。先执行: .\restart_server.ps1 然后重跑本脚本"
  Write-Host ("[FAIL] 1.healthz   " + $_.Exception.Message) -ForegroundColor Red
  return
}

try {
  $login = Invoke-RestMethod "$base/api/auth/login" -Method Post -ContentType "application/json" -Body '{"device_id":"diag-test"}' -TimeoutSec 10
  $h = @{ Authorization = "Bearer $($login.token)" }
  Check "2.登录" ($null -ne $login.token) "token_len=$($login.token.Length)"
} catch { Check "2.登录" $false $_.Exception.Message }

try {
  $info = Invoke-RestMethod "$base/api/debug/llm-info" -Headers $h -TimeoutSec 10
  Check "3.模型锁定" (-not [string]::IsNullOrEmpty($info.resolved_model)) ("resolved_model=" + $info.resolved_model)
} catch { Check "3.模型锁定" $false $_.Exception.Message }

try {
  $img = Invoke-RestMethod "$base/api/story/scene-image" -Method Post -ContentType "application/json" -Headers $h -TimeoutSec 30 -Body '{"line_key":"wugong","node_key":"n5_sunrise","scene_desc":"凌晨的金顶山巅，云海尽头太阳跳出地平线，两个徒步者剪影相对而立","character_name":"苏离"}'
  Check "4.配图接口" ($img.ok -and $img.url -like "/api/scene-file/*") ("url=" + $img.url)
} catch { Check "4.配图接口" $false $_.Exception.Message }

try {
  $list = Invoke-RestMethod "$base/api/story/scene-images?line_key=wugong" -Headers $h -TimeoutSec 10
  Check "5.图库列表" ($list.items.Count -gt 0) ("$($list.items.Count)张 首张=" + $list.items[0].url)
} catch { Check "5.图库列表" $false $_.Exception.Message }

try {
  if ($null -eq $list -or $list.items.Count -eq 0) { throw "无图库数据（第5项未通过，本项跳过）" }
  $r = Invoke-WebRequest ($base + $list.items[0].url) -UseBasicParsing -TimeoutSec 15
  Check "6.图片HTTP" ($r.StatusCode -eq 200 -and $r.Headers["Content-Type"] -like "image/*") ("$([math]::Round($r.RawContentLength/1KB,1)) KB")
} catch { Check "6.图片HTTP" $false $_.Exception.Message }

Write-Host ""
Write-Host ("===== 汇总：通过 $pass / 6，失败 $fail =====") -ForegroundColor $(if ($fail -eq 0) { "Green" } else { "Yellow" })