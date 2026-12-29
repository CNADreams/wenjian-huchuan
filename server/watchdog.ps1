<#
    手机 <-> 电脑 传文件服务 · 自检脚本
    --------------------------------------------------------------
    由计划任务「手机互传-服务自检」每 5 分钟调用一次。做两件事：
      1) 传文件服务不在  -> 拉起
      2) 公网隧道不在    -> 拉起（前提：程序\公网访问已启用.txt 存在）
    只有在"需要动手"时才写日志：watchdog.log（正常时不写，不会撑大日志）
#>
$ErrorActionPreference = 'Continue'
$prog = $PSScriptRoot
$log  = Join-Path $prog 'watchdog.log'
$marker = Join-Path $prog '公网访问已启用.txt'

function W($m) {
    $line = '[' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '] ' + $m
    try { Add-Content -Path $log -Value $line -Encoding UTF8 } catch { }
}

# ---- 端口 ----
$port = 8080
$pf = Join-Path $prog 'port.txt'
if (Test-Path $pf) {
    $v = (Get-Content $pf -Raw -Encoding UTF8).Trim()
    if ($v -match '^\d+$') { $port = [int]$v }
}

# ==================== 1) 传文件服务 ====================
$procs = @(Get-CimInstance Win32_Process -Filter "Name like 'python%'" -ErrorAction SilentlyContinue |
           Where-Object { $_.CommandLine -like "*$prog*serve.py*" })
$listening = [bool](Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue)

# HTTP 实测才是唯一的健康判据。v7.8 之前：只要"进程0个但端口在"就强杀端口占用者，
# 但进程名/命令行特征可能因启动方式不同而匹配不到（如 pstool-service.exe、打包版、
# 或命令行路径差异），导致误判"进程0个"，每分钟杀掉一个正在下载的健康服务，
# 手机下载 2.5MB 约需 20 秒，恰好被腰斩成「未知/0B/已暂停」。
# 现在：只要页面能在 8 秒内返回任何 HTTP 状态码（含 401），就认定健康，绝不动它。
$healthy = $false
if ($listening) {
    try {
        $r = Invoke-WebRequest -Uri ('http://127.0.0.1:' + $port + '/') -UseBasicParsing -TimeoutSec 8 -ErrorAction Stop
        $healthy = ($r.StatusCode -ge 200 -and $r.StatusCode -lt 500)
    } catch {
        if ($_.Exception.Response -ne $null) { $healthy = $true }
    }
}

if (-not $healthy) {
    # 端口已被占但 HTTP 探测失败：说明进程可能卡死。清理时按"端口占用者"精确找 PID，
    # 不再依赖进程名/命令行特征，避免误杀或漏杀。
    if ($listening) {
        $owners = @(Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue |
                    Select-Object -ExpandProperty OwningProcess -Unique)
        if ($owners.Count -gt 0) {
            W ('端口 ' + $port + ' 在监听但页面无响应（可能卡死），清理占用进程 ' + ($owners -join ','))
            foreach ($op in $owners) {
                Stop-Process -Id $op -Force -ErrorAction SilentlyContinue
            }
            Start-Sleep -Milliseconds 800
        }
    } else {
        W ('服务不在，正在启动（端口 ' + $port + '）')
    }
    Start-Process -FilePath (Join-Path $prog 'python\pythonw.exe') `
        -ArgumentList ('"' + (Join-Path $prog 'serve.py') + '"', "$port") `
        -WorkingDirectory $prog -WindowStyle Hidden
    Start-Sleep -Seconds 4
    if (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue) {
        W ('已拉起服务，端口 ' + $port + ' 正在监听')
    } else {
        W '服务拉起失败！请查看 server.log'
    }
}

# ==================== 2) 公网隧道（启用时） ====================
# 自动关闭：到期文件存在且已过时刻 -> 关隧道并撤销启用标记，不再拉起。
$expiryFile = Join-Path $prog '公网访问到期.txt'
if ((Test-Path $marker) -and (Test-Path $expiryFile)) {
    try {
        $exp = [datetime]::Parse((Get-Content $expiryFile -Raw -Encoding UTF8).Trim())
        if ((Get-Date) -ge $exp) {
            W ('公网访问已到期（' + $exp.ToString('yyyy-MM-dd HH:mm:ss') + '），自动关闭隧道')
            $ps1stop = Join-Path $prog 'public-tunnel.ps1'
            if (Test-Path $ps1stop) {
                & powershell -NoProfile -ExecutionPolicy Bypass -File $ps1stop -Stop -Silent | Out-Null
            }
            Remove-Item $marker -Force -ErrorAction SilentlyContinue
            Remove-Item $expiryFile -Force -ErrorAction SilentlyContinue
        }
    } catch { }
}
if (Test-Path $marker) {
    $cf = @(Get-CimInstance Win32_Process -Filter "Name='cloudflared.exe'" -ErrorAction SilentlyContinue |
            Where-Object { $_.CommandLine -like "*127.0.0.1:$port*" })
    if ($cf.Count -eq 0) {
        W '公网隧道不在，正在拉起（地址会换成新的，看 公网地址.txt）'
        $ps1 = Join-Path $prog 'public-tunnel.ps1'
        if (Test-Path $ps1) {
            & powershell -NoProfile -ExecutionPolicy Bypass -File $ps1 -Silent | Out-Null
            $cf2 = @(Get-CimInstance Win32_Process -Filter "Name='cloudflared.exe'" -ErrorAction SilentlyContinue |
                     Where-Object { $_.CommandLine -like "*127.0.0.1:$port*" })
            if ($cf2.Count -gt 0) {
                $u = ''
                $af = Join-Path $prog '公网地址.txt'
                if (Test-Path $af) {
                    $u = [regex]::Match((Get-Content $af -Raw -Encoding UTF8), 'https://[a-z0-9][a-z0-9-]*\.trycloudflare\.com(?::\d+)?').Value
                }
                W ('已拉起公网隧道：' + $u)
            } else {
                W '公网隧道拉起失败（5 分钟后会再试）'
            }
        } else {
            W '找不到 public-tunnel.ps1，无法拉起隧道'
        }
    }
}
