# restart_server.ps1 v3 —— 无缓冲启动 + 实际PID自检 + 端口自动清场
$root = "C:\Users\ghfan\tongluren\backend"
New-Item -ItemType Directory -Path "$root\logs" -Force | Out-Null
Write-Host "[1/4] 停止旧服务进程..." -ForegroundColor Cyan
Get-Process python -ErrorAction SilentlyContinue |
  Where-Object { $_.Path -like "$root*" } | Stop-Process -Force
Start-Sleep -Seconds 1
$occ = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($occ) {
  $occ | ForEach-Object {
    $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
    Write-Host ("  清理8000端口占用者: PID " + $p.Id + " " + $p.ProcessName) -ForegroundColor Yellow
    Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
  }
  Start-Sleep -Seconds 1
}
$env:PYTHONIOENCODING = "utf-8"
Write-Host "[2/4] 后台启动（-u 无缓冲，横幅实时落盘）..." -ForegroundColor Cyan
$proc = Start-Process -FilePath "$root\.venv\Scripts\python.exe" `
  -ArgumentList "-u","-m","uvicorn","app.main:app","--port","8000" `
  -WorkingDirectory $root -WindowStyle Hidden -PassThru `
  -RedirectStandardOutput "$root\logs\uvicorn_out.log" `
  -RedirectStandardError "$root\logs\uvicorn_err.log"
Write-Host "      launcher PID=$($proc.Id)"
Write-Host "[3/4] 等待健康检查..." -ForegroundColor Cyan
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
  Start-Sleep -Milliseconds 500
  try {
    $hz = Invoke-RestMethod "http://127.0.0.1:8000/healthz" -TimeoutSec 2 -ErrorAction Stop
    if ($hz.ok) { $ok = $true; break }
  } catch {}
}
if ($ok) {
  Write-Host "服务就绪 OK" -ForegroundColor Green
  Write-Host "[4/4] 校验实际服务进程..." -ForegroundColor Cyan
  Start-Sleep -Milliseconds 800
  $m = Select-String -Path "$root\logs\uvicorn_err.log" -Pattern 'Started server process \[(\d+)\]' | Select-Object -Last 1
  if ($m) {
    $realPid = $m.Matches[0].Groups[1].Value
    if ("$realPid" -eq "$($proc.Id)") {
      Write-Host "实际服务进程 PID=$realPid（与启动器一致）" -ForegroundColor Green
    } else {
      Write-Warning "实际服务进程 PID=$realPid（启动器返回 $($proc.Id)）——以 $realPid 为准（重定向进程树所致，无碍）"
    }
  } else { Write-Warning "日志中未找到 Started server process 行" }
  Write-Host "看横幅(stdout): Get-Content $root\logs\uvicorn_out.log -Tail 12 -Encoding UTF8" -ForegroundColor Gray
  Write-Host "看运行日志(stderr): Get-Content $root\logs\uvicorn_err.log -Tail 12 -Encoding UTF8" -ForegroundColor Gray
} else {
  Write-Warning "健康检查超时，启动日志尾部如下："
  Get-Content "$root\logs\uvicorn_err.log" -Tail 30 -Encoding UTF8 -ErrorAction SilentlyContinue
}