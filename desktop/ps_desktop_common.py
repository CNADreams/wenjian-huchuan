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
    },
    'dark': {
        'BG': _rgb(14, 17, 22), 'CARD': _rgb(22, 27, 34),
        'CARD2': _rgb(29, 35, 44), 'LINE': _rgb(42, 50, 61),
        'TXT': _rgb(230, 235, 243), 'SUB': _rgb(147, 160, 180),
        'ACCENT': _rgb(122, 162, 255), 'ACCENT_DK': _rgb(61, 107, 224),
        'ACCENT2': _rgb(28, 39, 64), 'DANGER': _rgb(255, 115, 115),
        'DANGER2': _rgb(54, 31, 33), 'DANGER_LINE': _rgb(92, 48, 52),
        'ROW_ALT': _rgb(25, 31, 39),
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
        rel = parse_release(data)
        if rel and is_newer(rel['tag'], current_ver):
            return rel
    except Exception:
        pass
    return None
