<#
    Cloudflare 隧道（把本机的传文件服务映射到公网）
    --------------------------------------------------------------
    作用：让手机在"任何网络"（流量、别的 Wi-Fi）也能打开传文件页面。
    用法（都是双击 程序\ 里的三个 .cmd）：
        启动公网访问.cmd   起隧道，并把公网地址写进 公网地址.txt
        停止公网访问.cmd   关掉隧道
        查看公网地址.cmd   看当前地址 + 运行状态
    参数：-Stop  -Show  -Silent（静默，不打印，开机自启用）
    说明：用的是 Cloudflare 免费"快速隧道"，不需要域名、不用改路由器，
          但**每次重启隧道地址会变**——变了就重新看一眼 公网地址.txt。
#>
param(
    [switch]$Stop,
    [switch]$Show,
    [switch]$Silent
)

$ErrorActionPreference = 'Continue'
$prog = $PSScriptRoot
$cf   = Join-Path $prog 'cloudflared.exe'
$log  = Join-Path $prog 'cloudflared.log'
$addr = Join-Path $prog '公网地址.txt'
$portFile = Join-Path $prog 'port.txt'
$expiryFile = Join-Path $prog '公网访问到期.txt'  # 自动关闭时刻（ISO 时间），watchdog 到期关隧道
$localPort = 8080
# v8.2：部分移动网络拦截 443，公网地址统一带 Cloudflare 备用 HTTPS 端口
$publicPort = 8443
if (Test-Path $portFile) { $v = (Get-Content $portFile -Raw -Encoding UTF8).Trim(); if ($v -match '^\d+$') { $localPort = [int]$v } }

function Say($m, $c = 'Gray') { if (-not $Silent) { Write-Host $m -ForegroundColor $c } }
function Get-PublicUrl {
    if (-not (Test-Path $log)) { return $null }
    $txt = ''
    foreach ($__f in @($log, ($log + '.err'))) { if (Test-Path $__f) { $txt += (Get-Content $__f -Raw -ErrorAction SilentlyContinue) } }
    $m = [regex]::Match($txt, 'https://[a-z0-9][a-z0-9-]*\.trycloudflare\.com(?::\d+)?')
    if ($m.Success) {
        $u = $m.Value
        if ($u -notmatch ':\d+$') { $u = $u + ':' + $publicPort }
        return $u
    } else { return $null }
}
function Running { [bool](Get-CimInstance Win32_Process -Filter "Name='cloudflared.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*127.0.0.1:$localPort*" }) }

# ---------------- 停止 ----------------
if ($Stop) {
    Get-CimInstance Win32_Process -Filter "Name='cloudflared.exe'" -ErrorAction SilentlyContinue | Where-Object { $_.CommandLine -like "*127.0.0.1:$localPort*" } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
    Start-Sleep -Milliseconds 800
    Say ('  公网访问已停止（现在只有同一局域网内能访问）') 'Yellow'
    Say ('  要恢复：双击 启动公网访问.cmd') 'Gray'
    Remove-Item (Join-Path $prog '公网访问已启用.txt') -Force -ErrorAction SilentlyContinue
    exit 0
}

# ---------------- 查看 ----------------
if ($Show) {
    $u = Get-PublicUrl
    Say ''
    Say '======== 公网访问状态 ========' 'Cyan'
    Say ('  隧道进程 : ' + $(if (Running) { '运行中' } else { '未运行' }))
    Say ('  公网地址 : ' + $(if ($u) { $u } else { '（还没有，先双击 启动公网访问.cmd）' })) $(if ($u) { 'Green' } else { 'Yellow' })
    Say ('  地址文件 : ' + $addr)
    if (Test-Path $expiryFile) { Say ('  自动关闭 : ' + (Get-Content $expiryFile -Raw -Encoding UTF8).Trim() + '（到期由自检脚本关闭）') 'Yellow' }
    Say ('  局域网地址: http://' + ((Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
            Where-Object { $_.IPAddress -notlike '127.*' -and $_.PrefixOrigin -ne 'WellKnown' } |
            Select-Object -First 1).IPAddress) + ':' + $localPort) 'Gray'
    Say ''
    if (-not $Silent) { Read-Host '按回车关闭' | Out-Null }
    exit 0
}

# ---------------- 启动 ----------------
Say ''
Say '======== 启动公网访问（Cloudflare 隧道）========' 'Cyan'


# ---------------- 安全检查：警告 / 强密码 / 确认 ----------------
# 公网隧道 = 把文件服务暴露给整个互联网，只靠账号密码挡着。
Say ''
Say '  ⚠ 警告：公网访问开启后，任何人拿到地址都能尝试登录你的文件服务。' 'Red'
Say '     请确认管理员密码足够强（建议 12 位以上、字母+数字+符号混合），' 'Yellow'
Say '     不用时请及时运行「停止公网访问」；默认 2 小时后自动关闭。' 'Yellow'
$adminPw = ''
foreach ($setName in @('后台设置.txt', 'auth.txt')) {
    $setPath = Join-Path $prog $setName
    if (Test-Path $setPath) {
        foreach ($line in [IO.File]::ReadAllLines($setPath, [Text.Encoding]::UTF8)) {
            if ($line -match '^\s*(口令码|管理员密码|密码)\s*[：:]\s*(.+?)\s*$') { $adminPw = $Matches[2]; break }
        }
        if ($adminPw) { break }
    }
}
$pwWeak = $false; $pwWhy = ''
if (-not $adminPw) { $pwWeak = $true; $pwWhy = '未检测到管理员密码（可能尚未设置）' }
elseif ($adminPw.Length -lt 12) { $pwWeak = $true; $pwWhy = ('管理员密码只有 ' + $adminPw.Length + ' 位（建议至少 12 位）') }
elseif (($adminPw -notmatch '[A-Za-z]') -or ($adminPw -notmatch '\d')) { $pwWeak = $true; $pwWhy = '管理员密码缺少字母或数字混合' }
if ($pwWeak -and -not $Force) {
    Say ('  ✖ 已拒绝开启公网访问：' + $pwWhy) 'Red'
    Say '     请先在后台设置里改强密码；确要强行开启可加参数 -Force。' 'Yellow'
    if (-not $Silent) { Read-Host '按回车关闭' | Out-Null }
    exit 2
}
if ($pwWeak) { Say ('  ⚠ 强行开启（-Force）：' + $pwWhy) 'Red' }
if (-not $Silent -and -not $Force) {
    $ans = Read-Host '  确认开启公网访问？输入 y 继续'
    if ($ans -notmatch '^[yY]') { Say '  已取消。' 'Yellow'; exit 0 }
}
if ($Hours -le 0) { $Hours = 2 }

if (-not (Test-Path $cf)) { Say ('  找不到 cloudflared.exe：' + $cf) 'Red'; exit 1 }

if (Running) {
    $u = Get-PublicUrl
    Say ('  隧道已在运行，无需重复启动') 'Yellow'
    Say ('  当前公网地址 : ' + $u) 'Green'
    $exp = (Get-Date).AddHours($Hours).ToString('yyyy-MM-ddTHH:mm:ss')
    [IO.File]::WriteAllText($expiryFile, $exp, (New-Object Text.UTF8Encoding($false)))
    Say ('  自动关闭   : ' + $exp + '（已顺延）') 'Yellow'
    if (-not $Silent) { Read-Host '按回车关闭' | Out-Null }
    exit 0
}

Remove-Item $log -Force -ErrorAction SilentlyContinue
Say ('  正在连接 Cloudflare（约 10~30 秒）...') 'Gray'
Remove-Item ($log + '.err') -Force -ErrorAction SilentlyContinue
$cmdLine = 'cmd.exe /c ""' + $cf + '" tunnel --url http://127.0.0.1:' + $localPort + ' --no-autoupdate > "' + $log + '" 2>&1"'
$started = $false
try {
    $si = ([wmiclass]'Win32_ProcessStartup').CreateInstance()
    $si.ShowWindow = 0
    $res = ([wmiclass]'Win32_Process').Create($cmdLine, $prog, $si)
    if ($res.ReturnValue -eq 0) { $started = $true }
} catch { }
if (-not $started) {
    Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmdLine } -ErrorAction SilentlyContinue | Out-Null
}

$url = $null
foreach ($i in 1..20) {
    Start-Sleep -Seconds 3
    $url = Get-PublicUrl
    if ($url) { break }
}

if ($url) {
    $text = @(
        '公网地址（手机在任何网络打开它就能传文件）：',
        $url,
        '',
        ('局域网地址：http://' + ((Get-NetIPAddress -AddressFamily IPv4 -ErrorAction SilentlyContinue |
            Where-Object { $_.IPAddress -notlike '127.*' -and $_.PrefixOrigin -ne 'WellKnown' } |
            Select-Object -First 1).IPAddress) + ':' + $localPort),
        ('访问口令：见电脑上 程序\后台设置.txt 的「口令码：」'),
        ('生成时间：' + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')),
        '',
        '★ 每次重启隧道（或重启电脑）地址都会变，变了就重新看这个文件。',
        '  想在电脑上查看：双击 程序\查看公网地址.cmd'
    ) -join "`r`n"
    [IO.File]::WriteAllText($addr, $text, (New-Object Text.UTF8Encoding($true)))
    [IO.File]::WriteAllText((Join-Path $prog '公网访问已启用.txt'), (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), (New-Object Text.UTF8Encoding($false)))
    $exp = (Get-Date).AddHours($Hours).ToString('yyyy-MM-ddTHH:mm:ss')
    [IO.File]::WriteAllText($expiryFile, $exp, (New-Object Text.UTF8Encoding($false)))

    # 2026-12-05：把最新地址同步进 后台设置.txt，与私人空间里的 公网地址.txt 始终一致。
    # 服务端 serve.py 的 sync_public_addr() 做的是同一件事，两边任一先跑都能对齐。
    try {
        $setFile = Join-Path $prog '后台设置.txt'
        if (Test-Path $setFile) {
            $stamp = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
            $lines = [IO.File]::ReadAllLines($setFile, [Text.Encoding]::UTF8)
            $hasUrl = $false; $hasWhen = $false; $out = @()
            foreach ($l in $lines) {
                if ($l -match '^\s*公网地址\s*[：:]') {
                    $out += ('公网地址：' + $url); $hasUrl = $true
                } elseif ($l -match '^\s*公网地址生成时间\s*[：:]') {
                    $out += ('公网地址生成时间：' + $stamp); $hasWhen = $true
                } else {
                    $out += $l
                }
            }
            if (-not $hasUrl) {
                $out += ''
                $out += '# ⑥ 公网地址（隧道每次重启自动改写，不用手改）'
                $out += ('公网地址：' + $url)
                $out += ('公网地址生成时间：' + $stamp)
            } elseif (-not $hasWhen) {
                $out += ('公网地址生成时间：' + $stamp)
            }
            [IO.File]::WriteAllLines($setFile, $out, (New-Object Text.UTF8Encoding($false)))
            Say ('  已同步     : 后台设置.txt') 'Gray'
        }
    } catch { }

    # 2026-12-05：不再把公网地址复制进共享目录。
    # 之前那份副本会出现在手机文件列表里，等于把入口地址公开给所有能进页面的人。
    # 现在只有“所有者”在网页点“公网”才看得到，见 serve.py 的 /api/public_url。
    $sdFile = Join-Path $prog 'share_dir.txt'
    if (Test-Path $sdFile) {
        try {
            $sdDir = (Get-Content $sdFile -Raw -Encoding UTF8).Trim()
            if ($sdDir -and (Test-Path $sdDir)) {
                $leak = Join-Path $sdDir '公网地址.txt'
                if (Test-Path $leak) { Remove-Item $leak -Force -ErrorAction SilentlyContinue }
                # 改写到保险箱文件夹（需要密码才能看），保持手机也能查到最新地址
                $lockJson = Join-Path $prog 'lock.json'
                $lockDirName = '私人空间'
                if (Test-Path $lockJson) {
                    try {
                        $lj = Get-Content $lockJson -Raw -Encoding UTF8 | ConvertFrom-Json
                        if ($lj.dir) { $lockDirName = $lj.dir }
                    } catch { }
                }
                $lockDir = Join-Path $sdDir $lockDirName
                if (Test-Path $lockDir) { Copy-Item $addr (Join-Path $lockDir '公网地址.txt') -Force -ErrorAction SilentlyContinue }
            }
        } catch { }
    }
    Say ''
    Say ('  ✔ 公网地址 : ' + $url) 'Green'
    Say ('  已写入     : ' + $addr) 'Gray'
    Say ('  手机上打开这个地址 → 输口令 → 就能用了（流量/任何网络都行）') 'Gray'
    Say ('  ⚠ 公网访问已开启，将于 ' + $exp + ' 自动关闭；提前关闭请运行「停止公网访问」') 'Yellow'
    try {
        $r = Invoke-WebRequest $url -UseBasicParsing -TimeoutSec 20
        Say ('  自检       : HTTP ' + $r.StatusCode + ' ✔') 'Green'
    } catch { Say ('  自检失败（可能是本机到 Cloudflare 的线路问题）：' + $_.Exception.Message) 'Yellow' }
} else {
    Say '  没拿到地址，看日志：' + $log + '.err' 'Red'
    Get-Content ($log + '.err') -Tail 8 -ErrorAction SilentlyContinue | ForEach-Object { '    ' + $_ }
}
if (-not $Silent) { Read-Host '按回车关闭' | Out-Null }
