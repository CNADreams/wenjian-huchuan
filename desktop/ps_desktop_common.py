# -*- coding: utf-8 -*-
"""桌面端可独立测试的纯函数：主题调色板、系统深色检测、版本比较。

desktop_app.py 是纯 Win32 代码，非 Windows 无法导入；把不依赖 Win32 的
逻辑放这里，CI 在 Linux 上也能测。只用标准库。
"""
import json
import re
import urllib.request

GITHUB_REPO = 'CNADreams/wenjian-huchuan'
RELEASES_API = 'https://api.github.com/repos/%s/releases/latest' % GITHUB_REPO
RELEASES_PAGE = 'https://github.com/%s/releases' % GITHUB_REPO

THEME_MODES = ('system', 'light', 'dark')
THEME_TXT = {'system': '跟随系统', 'light': '浅色', 'dark': '深色'}


def _rgb(r, g, b):
    return r | (g << 8) | (b << 16)


# 与网页端 CSS 变量一一对应（浅色 / 深色）
PALETTES = {
    'light': {
        'BG': _rgb(243, 245, 249), 'CARD': _rgb(255, 255, 255),
        'CARD2': _rgb(246, 248, 251), 'LINE': _rgb(228, 232, 240),
        'TXT': _rgb(20, 25, 34), 'SUB': _rgb(121, 131, 154),
        'ACCENT': _rgb(53, 104, 240), 'ACCENT_DK': _rgb(43, 86, 207),
        'ACCENT2': _rgb(233, 239, 255), 'DANGER': _rgb(221, 71, 71),
        'DANGER2': _rgb(253, 238, 238), 'DANGER_LINE': _rgb(247, 212, 212),
        'ROW_ALT': _rgb(250, 251, 253),
        'WARN': _rgb(190, 110, 20), 'WARN2': _rgb(255, 241, 227),
    },
    'dark': {
        'BG': _rgb(14, 17, 22), 'CARD': _rgb(22, 27, 34),
        'CARD2': _rgb(29, 35, 44), 'LINE': _rgb(42, 50, 61),
        'TXT': _rgb(230, 235, 243), 'SUB': _rgb(147, 160, 180),
        'ACCENT': _rgb(122, 162, 255), 'ACCENT_DK': _rgb(61, 107, 224),
        'ACCENT2': _rgb(28, 39, 64), 'DANGER': _rgb(255, 115, 115),
        'DANGER2': _rgb(54, 31, 33), 'DANGER_LINE': _rgb(92, 48, 52),
        'ROW_ALT': _rgb(25, 31, 39),
        'WARN': _rgb(255, 183, 102), 'WARN2': _rgb(56, 40, 20),
    },
}


def normalize_theme_mode(value):
    return value if value in THEME_MODES else 'system'


def system_dark():
    """读 Windows 注册表 AppsUseLightTheme；非 Windows/读不到返回 False。"""
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r'Software\Microsoft\Windows\CurrentVersion\Themes\Personalize')
        try:
            value, _ = winreg.QueryValueEx(key, 'AppsUseLightTheme')
        finally:
            winreg.CloseKey(key)
        return int(value) == 0
    except Exception:
        return False


def resolve_theme(mode, sys_dark=None):
    """主题模式 -> 实际 'light'/'dark'。sys_dark 可注入便于测试。"""
    mode = normalize_theme_mode(mode)
    if mode in ('light', 'dark'):
        return mode
    if sys_dark is None:
        sys_dark = system_dark()
    return 'dark' if sys_dark else 'light'


def palette_for(mode, sys_dark=None):
    return dict(PALETTES[resolve_theme(mode, sys_dark)])


def parse_version(text):
    """'v11.2.1' -> (11, 2, 1)；解析不了返回 ()。"""
    m = re.match(r'^\s*v?(\d+(?:\.\d+){0,3})', str(text or ''))
    if not m:
        return ()
    return tuple(int(x) for x in m.group(1).split('.'))


def is_newer(latest, current):
    a, b = parse_version(latest), parse_version(current)
    if not a or not b:
        return False
    n = max(len(a), len(b))
    return a + (0,) * (n - len(a)) > b + (0,) * (n - len(b))


def parse_release(data):
    """GitHub Releases API JSON -> {tag, name, url} 或 None。"""
    if not isinstance(data, dict):
        return None
    tag = str(data.get('tag_name') or '').strip()
    if not parse_version(tag):
        return None
    return {'tag': tag.lstrip('vV'),
            'name': str(data.get('name') or tag)[:120],
            'url': str(data.get('html_url') or RELEASES_PAGE)}


def check_update(current_ver, opener=None, timeout=6):
    """查 GitHub 最新 Release；有新版返回 dict，否则 None。失败静默。"""
    try:
        req = urllib.request.Request(
            RELEASES_API,
            headers={'Accept': 'application/vnd.github+json',
                     'User-Agent': 'PhoneShare/' + str(current_ver)})
        open_fn = opener.open if opener is not None else urllib.request.urlopen
        with open_fn(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode('utf-8'))
        rel = parse_release_full(data)
        if rel and is_newer(rel['tag'], current_ver):
            return rel
    except Exception:
        pass
    return None


# ---------- 内置在线更新 ----------
# 只认官方仓库 Release 资产；下载后必须 SHA256 校验通过才允许安装。
import hashlib
import os
import zipfile

UPDATE_ASSET_RE = re.compile(r'^PhoneShare-v[\d.]+-win\.zip$', re.I)
OFFICIAL_ASSET_PREFIX = 'https://github.com/%s/releases/download/' % GITHUB_REPO


def parse_release_full(data):
    """Releases API JSON -> 含更新日志与资产的 dict，或 None。"""
    base = parse_release(data)
    if not base:
        return None
    assets = []
    for a in data.get('assets') or []:
        if isinstance(a, dict):
            assets.append({'name': str(a.get('name') or ''),
                           'url': str(a.get('browser_download_url') or ''),
                           'size': int(a.get('size') or 0)})
    base['body'] = str(data.get('body') or '')[:4000]
    base['assets'] = assets
    return base


def select_update_asset(rel):
    """挑更新包与校验文件；URL 必须来自官方仓库 Release，否则拒绝。"""
    pkg = sums = None
    for a in (rel or {}).get('assets') or []:
        if not a['url'].startswith(OFFICIAL_ASSET_PREFIX):
            continue
        if UPDATE_ASSET_RE.match(a['name']):
            pkg = a
        elif a['name'] == 'SHA256SUMS':
            sums = a
    return pkg, sums


def parse_sha256sums(text, filename):
    for line in str(text or '').splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[-1].lstrip('*') == filename \
                and re.fullmatch(r'[0-9a-fA-F]{64}', parts[0]):
            return parts[0].lower()
    return None


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 256), b''):
            h.update(chunk)
    return h.hexdigest()


def verify_package(path, expected):
    """校验失败/无期望值一律 False，调用方必须拒绝安装。"""
    if not expected:
        return False
    try:
        return file_sha256(path) == expected.lower()
    except OSError:
        return False


def download_file(url, dest, progress=None, opener=None, timeout=60):
    """流式下载官方资产；progress(已下字节, 总字节) 回调。返回 dest。"""
    if not url.startswith(OFFICIAL_ASSET_PREFIX):
        raise ValueError('非官方下载地址，拒绝下载')
    req = urllib.request.Request(
        url, headers={'User-Agent': 'PhoneShare-Updater'})
    open_fn = opener.open if opener is not None else urllib.request.urlopen
    done = 0
    with open_fn(req, timeout=timeout) as resp, open(dest, 'wb') as out:
        total = int(resp.headers.get('Content-Length') or 0)
        while True:
            chunk = resp.read(1024 * 128)
            if not chunk:
                break
            out.write(chunk)
            done += len(chunk)
            if progress:
                progress(done, total)
    return dest


def safe_extract(zip_path, dest_dir):
    """解压更新包，拒绝路径穿越条目。返回解压文件数。"""
    os.makedirs(dest_dir, exist_ok=True)
    root = os.path.abspath(dest_dir)
    count = 0
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            target = os.path.abspath(os.path.join(root, info.filename))
            if target != root and not target.startswith(root + os.sep):
                raise ValueError('更新包含非法路径：%s' % info.filename)
            z.extract(info, root)
            if not info.is_dir():
                count += 1
    return count


def build_update_script(staged_dir, install_dir, restart_exe, pid=0):
    """生成退出后执行的 bat：等旧进程退出→备份旧版→覆盖→重启；失败回滚。

    备份目录为 install_dir 同级的 .phoneshare-backup，覆盖失败时从备份恢复。
    """
    def q(p):
        return '"%s"' % str(p).replace('"', '')
    backup = os.path.join(os.path.dirname(os.path.abspath(install_dir)),
                          '.phoneshare-backup')
    lines = [
        '@echo off',
        'chcp 65001 >nul',
        'rem PhoneShare 在线更新：等待旧进程退出后覆盖安装',
    ]
    if pid:
        lines += [':wait',
                  'tasklist /FI "PID eq %d" 2>nul | find "%d" >nul' % (pid, pid),
                  'if not errorlevel 1 (timeout /t 1 /nobreak >nul & goto wait)']
    # 单 exe 发布包：staged 里只有重启 exe 时，只备份/替换这一个文件，
    # 不动安装目录里的其他文件（旧版残留文件保留无害）。
    try:
        staged_files = sorted(os.listdir(staged_dir))
    except OSError:
        staged_files = []
    if staged_files == [restart_exe]:
        target = os.path.join(install_dir, restart_exe)
        bak = target + '.bak'
        lines += [
            # 单 exe 被启动器/服务子进程占用，必须先结束同名进程才能覆盖
            'taskkill /IM %s /F >nul 2>nul' % q(restart_exe),
            'timeout /t 1 /nobreak >nul',
            'if exist %s del /q %s' % (q(bak), q(bak)),
            'if exist %s copy /y %s %s >nul' % (q(target), q(target), q(bak)),
            'copy /y %s %s >nul' % (q(os.path.join(staged_dir, restart_exe)), q(target)),
            'if errorlevel 1 (',
            '  if exist %s copy /y %s %s >nul' % (q(bak), q(bak), q(target)),
            '  start "" %s' % q(target),
            '  exit /b 1',
            ')',
            'if exist %s del /q %s' % (q(bak), q(bak)),
            'start "" %s' % q(target),
            'del "%~f0"',
        ]
        return '\r\n'.join(lines) + '\r\n'
    lines += [
        'if exist %s rmdir /s /q %s' % (q(backup), q(backup)),
        'mkdir %s' % q(backup),
        'xcopy %s %s /e /i /y /q >nul' % (q(install_dir), q(backup)),
        'xcopy %s %s /e /i /y /q >nul' % (q(staged_dir), q(install_dir)),
        'if errorlevel 1 (',
        '  xcopy %s %s /e /i /y /q >nul' % (q(backup), q(install_dir)),
        '  start "" %s' % q(os.path.join(install_dir, restart_exe)),
        '  exit /b 1',
        ')',
        'rmdir /s /q %s' % q(backup),
        'start "" %s' % q(os.path.join(install_dir, restart_exe)),
        'del "%~f0"',
    ]
    return '\r\n'.join(lines) + '\r\n'
