# restart_server.ps1 v4 - unbuffered start + PID check + port cleanup + host 0.0.0.0
$root = "C:\Users\ghfan\tongluren\backend"
New-Item -ItemType Directory -Path "$root\logs" -Force | Out-Null
Write-Host "[1/4] Stop old server processes..." -ForegroundColor Cyan
Get-Process python -ErrorAction SilentlyContinue | Where-Object { $_.Path -like "$root*" } | Stop-Process -Force
Start-Sleep -Seconds 1
$occ = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if ($occ) {
    $occ | ForEach-Object {
        $p = Get-Process -Id $_.OwningProcess -ErrorAction SilentlyContinue
        Write-Host ("  Cleanup port 8000 occupant: PID " + $p.Id + " " + $p.ProcessName) -ForegroundColor Yellow
        Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue
    }
    Start-Sleep -Seconds 1
}
$env:PYTHONIOENCODING = "utf-8"
Write-Host "[2/4] Start in background (-u unbuffered)..." -ForegroundColor Cyan
$proc = Start-Process -FilePath "$root\.venv\Scripts\python.exe" `
    -ArgumentList "-u","-m","uvicorn","app.main:app","--host","0.0.0.0","--port","8000" `
    -WorkingDirectory $root -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput "$root\logs\uvicorn_out.log" `
    -RedirectStandardError "$root\logs\uvicorn_err.log"
Write-Host "  launcher PID=$($proc.Id)"
Write-Host "[3/4] Health check..." -ForegroundColor Cyan
$ok = $false
for ($i = 0; $i -lt 40; $i++) {
    Start-Sleep -Milliseconds 500
    try {
        $hz = Invoke-RestMethod "http://127.0.0.1:8000/healthz" -TimeoutSec 2 -ErrorAction Stop
        if ($hz.ok) { $ok = $true; break }
    } catch {}
}
if ($ok) {
    Write-Host "Server ready OK" -ForegroundColor Green
    Write-Host "[4/4] Verify real server PID..." -ForegroundColor Cyan
    Start-Sleep -Milliseconds 800
    $m = Select-String -Path "$root\logs\uvicorn_err.log" -Pattern 'Started server process \[(\d+)\]' | Select-Object -Last 1
    if ($m) {
        $realPid = $m.Matches[0].Groups[1].Value
        Write-Host "Real server PID=$realPid (launcher $($proc.Id))" -ForegroundColor Green
    } else {
        Write-Warning "No 'Started server process' line in log"
    }
    Write-Host "stdout: Get-Content $root\logs\uvicorn_out.log -Tail 12 -Encoding UTF8" -ForegroundColor Gray
    Write-Host "stderr: Get-Content $root\logs\uvicorn_err.log -Tail 12 -Encoding UTF8" -ForegroundColor Gray
} else {
    Write-Warning "Health check timeout. Tail of startup log:"
    Get-Content "$root\logs\uvicorn_err.log" -Tail 30 -Encoding UTF8 -ErrorAction SilentlyContinue
}