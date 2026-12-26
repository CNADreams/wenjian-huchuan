#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手机互传 原生桌面版 v8.3 —— 纯 Win32 主窗口（不依赖浏览器 / WebView2）

职责：以原生 Win32 窗口复用本地 8080 服务接口，提供文件管理、上传下载、
搜索、回收站与后台设置；手机端与网页端继续使用 serve.py 自带界面。
"""

import ctypes
import ctypes.wintypes as wintypes
import http.cookiejar
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

APP = '手机互传'
VER = '8.3'
TITLE = '手机互传 · 桌面版'

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
shell32 = ctypes.windll.shell32
kernel32 = ctypes.windll.kernel32

PVOID = ctypes.c_void_p
INT = ctypes.c_int
UINT = wintypes.UINT
DWORD = wintypes.DWORD
BOOL = wintypes.BOOL
HWND = wintypes.HWND
WPARAM = wintypes.WPARAM
LPARAM = wintypes.LPARAM
LRESULT = ctypes.c_ssize_t
HINSTANCE = HICON = HCURSOR = HBRUSH = HANDLE = PVOID
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, HWND, UINT, WPARAM, LPARAM)

# 64 位下必须完整声明每个 API 的 argtypes/restype，否则句柄会被截断
ole32 = ctypes.windll.ole32
comdlg32 = ctypes.windll.comdlg32
APIS = [
    (user32.RegisterClassExW, [PVOID], wintypes.ATOM),
    (user32.CreateWindowExW, [DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, DWORD,
                              INT, INT, INT, INT, HWND, PVOID, HINSTANCE, PVOID], HWND),
    (user32.DefWindowProcW, [HWND, UINT, WPARAM, LPARAM], LRESULT),
    (user32.SendMessageW, [HWND, UINT, WPARAM, PVOID], LRESULT),
    (user32.PostMessageW, [HWND, UINT, WPARAM, LPARAM], BOOL),
    (user32.SetWindowTextW, [HWND, wintypes.LPCWSTR], BOOL),
    (user32.GetWindowTextW, [HWND, wintypes.LPWSTR, INT], INT),
    (user32.SetDlgItemTextW, [HWND, INT, wintypes.LPCWSTR], BOOL),
    (user32.GetDlgItemTextW, [HWND, INT, wintypes.LPWSTR, INT], INT),
    (user32.GetDlgItem, [HWND, INT], HWND),
    (user32.ShowWindow, [HWND, INT], BOOL),
    (user32.UpdateWindow, [HWND], BOOL),
    (user32.DestroyWindow, [HWND], BOOL),
    (user32.EnableWindow, [HWND, BOOL], BOOL),
    (user32.SetFocus, [HWND], HWND),
    (user32.GetClientRect, [HWND, PVOID], BOOL),
    (user32.MoveWindow, [HWND, INT, INT, INT, INT, BOOL], BOOL),
    (user32.PostQuitMessage, [INT], None),
    (user32.GetMessageW, [PVOID, HWND, UINT, UINT], BOOL),
    (user32.TranslateMessage, [PVOID], BOOL),
    (user32.DispatchMessageW, [PVOID], LRESULT),
    (user32.MessageBoxW, [HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, UINT], INT),
    (user32.GetSystemMetrics, [INT], INT),
    (user32.LoadCursorW, [HINSTANCE, wintypes.LPCWSTR], HCURSOR),
    (user32.LoadIconW, [HINSTANCE, wintypes.LPCWSTR], HICON),
    (user32.GetSysColorBrush, [INT], HBRUSH),
    (user32.SetForegroundWindow, [HWND], BOOL),
    (user32.FindWindowW, [wintypes.LPCWSTR, wintypes.LPCWSTR], HWND),
    (user32.OpenClipboard, [HWND], BOOL),
    (user32.EmptyClipboard, [], BOOL),
    (user32.SetClipboardData, [UINT, PVOID], PVOID),
    (user32.CloseClipboard, [], BOOL),
    (gdi32.CreateFontIndirectW, [PVOID], PVOID),
    (gdi32.GetTextExtentPoint32W, [PVOID, wintypes.LPCWSTR, INT, PVOID], BOOL),
    (gdi32.SetBkMode, [PVOID, INT], INT),
    (gdi32.SetTextColor, [PVOID, DWORD], DWORD),
    (kernel32.GetModuleHandleW, [wintypes.LPCWSTR], HINSTANCE),
    (kernel32.GlobalAlloc, [UINT, ctypes.c_size_t], PVOID),
    (kernel32.GlobalLock, [PVOID], PVOID),
    (kernel32.GlobalUnlock, [PVOID], BOOL),
    (kernel32.GlobalFree, [PVOID], PVOID),
    (comdlg32.GetOpenFileNameW, [PVOID], BOOL),
    (comdlg32.GetSaveFileNameW, [PVOID], BOOL),
    (shell32.SHBrowseForFolderW, [PVOID], PVOID),
    (shell32.SHGetPathFromIDListW, [PVOID, wintypes.LPWSTR], BOOL),
    (ole32.CoTaskMemFree, [PVOID], None),
]
for _fn, _args, _ret in APIS:
    _fn.argtypes = _args
    _fn.restype = _ret

# ---------- Win32 结构 ----------
class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ('cbSize', UINT), ('style', UINT), ('lpfnWndProc', WNDPROC),
        ('cbClsExtra', INT), ('cbWndExtra', INT), ('hInstance', HINSTANCE),
        ('hIcon', HICON), ('hCursor', HCURSOR), ('hbrBackground', HBRUSH),
        ('lpszMenuName', wintypes.LPCWSTR), ('lpszClassName', wintypes.LPCWSTR),
        ('hIconSm', HICON),
    ]


class RECT(ctypes.Structure):
    _fields_ = [('left', INT), ('top', INT), ('right', INT), ('bottom', INT)]


class SIZE(ctypes.Structure):
    _fields_ = [('cx', INT), ('cy', INT)]


class MSG(ctypes.Structure):
    _fields_ = [('hwnd', HWND), ('message', UINT), ('wParam', WPARAM),
                ('lParam', LPARAM), ('time', DWORD), ('pt', wintypes.POINT)]


class LOGFONTW(ctypes.Structure):
    _fields_ = [
        ('lfHeight', INT), ('lfWidth', INT), ('lfEscapement', INT), ('lfOrientation', INT),
        ('lfWeight', INT), ('lfItalic', wintypes.BYTE), ('lfUnderline', wintypes.BYTE),
        ('lfStrikeOut', wintypes.BYTE), ('lfCharSet', wintypes.BYTE), ('lfOutPrecision', wintypes.BYTE),
        ('lfClipPrecision', wintypes.BYTE), ('lfQuality', wintypes.BYTE), ('lfPitchAndFamily', wintypes.BYTE),
        ('lfFaceName', wintypes.WCHAR * 32),
    ]


class OPENFILENAMEW(ctypes.Structure):
    _fields_ = [
        ('lStructSize', DWORD), ('hwndOwner', HWND), ('hInstance', HINSTANCE),
        ('lpstrFilter', wintypes.LPCWSTR), ('lpstrCustomFilter', wintypes.LPWSTR),
        ('nMaxCustFilter', DWORD), ('nFilterIndex', DWORD), ('lpstrFile', wintypes.LPWSTR),
        ('nMaxFile', DWORD), ('lpstrFileTitle', wintypes.LPWSTR), ('nMaxFileTitle', DWORD),
        ('lpstrInitialDir', wintypes.LPCWSTR), ('lpstrTitle', wintypes.LPCWSTR),
        ('Flags', DWORD), ('nFileOffset', wintypes.WORD), ('nFileExtension', wintypes.WORD),
        ('lpstrDefExt', wintypes.LPCWSTR), ('lCustData', LPARAM),
        ('lpfnHook', PVOID), ('lpTemplateName', wintypes.LPCWSTR),
        ('pvReserved', PVOID), ('dwReserved', DWORD), ('FlagsEx', DWORD),
    ]


class BROWSEINFOW(ctypes.Structure):
    _fields_ = [
        ('hwndOwner', HWND), ('pidlRoot', PVOID), ('pszDisplayName', wintypes.LPWSTR),
        ('lpszTitle', wintypes.LPCWSTR), ('ulFlags', UINT), ('lpfn', PVOID),
        ('lParam', LPARAM), ('iImage', INT),
    ]


class LVCOLUMNW(ctypes.Structure):
    _fields_ = [('mask', UINT), ('fmt', INT), ('cx', INT), ('pszText', wintypes.LPWSTR),
                ('cchTextMax', INT), ('iSubItem', INT), ('iImage', INT), ('iOrder', INT)]


class LVITEMW(ctypes.Structure):
    _fields_ = [('mask', UINT), ('iItem', INT), ('iSubItem', INT), ('state', UINT),
                ('stateMask', UINT), ('pszText', wintypes.LPWSTR), ('cchTextMax', INT),
                ('iImage', INT), ('lParam', LPARAM), ('iIndent', INT), ('iGroupId', INT),
                ('cColumns', UINT), ('puColumns', PVOID), ('piColFmt', PVOID), ('iGroup', INT)]


class NMHDR(ctypes.Structure):
    _fields_ = [('hwndFrom', HWND), ('idFrom', UINT), ('code', INT)]


# ---------- 常量 ----------
WS_OVERLAPPEDWINDOW = 0x00CF0000
WS_VISIBLE = 0x10000000
WS_CHILD = 0x40000000
WS_TABSTOP = 0x00010000
WS_BORDER = 0x00800000
WS_VSCROLL = 0x00200000
WS_EX_CLIENTEDGE = 0x00000200
BS_PUSHBUTTON = 0x00000000
ES_AUTOHSCROLL = 0x00000080
ES_PASSWORD = 0x00000020
SS_LEFT = 0x00000000
LVS_REPORT = 0x0001
LVS_SINGLESEL = 0x0004
LVS_SHOWSELALWAYS = 0x0008
LVS_EX_FULLROWSELECT = 0x00002000
LVS_EX_GRIDLINES = 0x00000001
LVS_EX_DOUBLEBUFFER = 0x00010000
LVCF_TEXT = 0x0004
LVCF_WIDTH = 0x0002
LVCF_SUBITEM = 0x0008
LVM_GETITEMCOUNT = 0x1004
LVM_GETITEMW = 0x1005
LVM_SETITEMW = 0x1006
LVM_INSERTITEMW = 0x1007
LVM_DELETEITEM = 0x1008
LVM_DELETEALLITEMS = 0x1009
LVM_GETNEXTITEM = 0x100C
LVM_INSERTCOLUMNW = 0x101B
LVM_SETITEMTEXTW = 0x102E
LVM_SETEXTENDEDLISTVIEWSTYLE = 0x1036
LVNI_SELECTED = 0x0002
LVIF_TEXT = 0x0001
LVIF_PARAM = 0x0004
WM_CREATE = 0x0001
WM_DESTROY = 0x0002
WM_SIZE = 0x0005
WM_COMMAND = 0x0111
WM_NOTIFY = 0x004E
WM_SETFONT = 0x0030
WM_GETFONT = 0x0031
WM_CLOSE = 0x0010
WM_USER = 0x0400
WM_INPUT_DONE = WM_USER + 91
WM_SETTINGS_DONE = WM_USER + 92
NM_DBLCLK = -3
IDI_APPLICATION = 32512
IDC_ARROW = 32512
COLOR_WINDOW = 5
SW_SHOW = 5
SW_HIDE = 0
MB_OK = 0
MB_YESNO = 4
MB_ICONINFORMATION = 0x40
MB_ICONWARNING = 0x30
MB_ICONERROR = 0x10
IDYES = 6
OFN_FILEMUSTEXIST = 0x00001000
OFN_ALLOWMULTISELECT = 0x00000200
OFN_EXPLORER = 0x00080000
OFN_PATHMUSTEXIST = 0x00000800
OFN_OVERWRITEPROMPT = 0x00000002
BIF_RETURNONLYFSDIRS = 0x00000001
BIF_NEWDIALOGSTYLE = 0x00000040
CW_USEDEFAULT = 0x80000000

CID_UPLOAD = 1001
CID_MKDIR = 1002
CID_DOWNLOAD = 1003
CID_RENAME = 1004
CID_DELETE = 1005
CID_REFRESH = 1006
CID_SEARCH = 1007
CID_RECYCLE = 1008
CID_SETTINGS = 1009
CID_UP = 1010
CID_WEB = 1011
CID_OPEN = 1012
CID_RESTORE = 1013
CID_PURGE = 1014
CID_ADDR = 1020
CID_STATUS = 1021
CID_LIST = 1030
CID_INPUT_EDIT = 1101
CID_INPUT_OK = 1102
CID_INPUT_CANCEL = 1103
CID_SET_COPY = 1201
CID_SET_QR = 1202
CID_SET_PW = 1203
CID_SET_CLOSE = 1204
CID_SET_REFRESH = 1205

_lf = LOGFONTW()
_lf.lfHeight = -14
_lf.lfWeight = 400
_lf.lfCharSet = 1
_lf.lfFaceName = 'Microsoft YaHei UI'
FONT = gdi32.CreateFontIndirectW(ctypes.byref(_lf))

# ---------- 运行态 ----------
STATE = {
    'base': 'http://127.0.0.1:8080',
    'hwnd': None,
    'addr': None,
    'status': None,
    'list': None,
    'cur': '',
    'view': 'files',       # files | recycle | search
    'entries': [],
    'texts': [],           # 防止 Win32 字符串缓存被回收
    'item_count': 0,
    'cookie': http.cookiejar.CookieJar(),
}

JAR = http.cookiejar.CookieJar()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(JAR),
    urllib.request.HTTPSHandler(context=None),
)
OPENER.addheaders = [('User-Agent', 'PhoneShare-Native/8.3')]

# 登录凭证持久化：与浏览器一样保存 psauth 签名 Cookie（30 天有效），
# 存放在 AppData 配置目录，不进入源码或公开仓库。
CFG_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), APP)
COOKIE_FILE = os.path.join(CFG_DIR, '.native_cookie')


def load_saved_cookie():
    try:
        with open(COOKIE_FILE, encoding='utf-8') as f:
            token = f.read().strip()
        return token if len(token) > 20 else ''
    except OSError:
        return ''


def save_cookie_value(token):
    try:
        os.makedirs(CFG_DIR, exist_ok=True)
        with open(COOKIE_FILE, 'w', encoding='utf-8') as f:
            f.write(token)
    except OSError:
        pass


def clear_saved_cookie():
    try:
        if os.path.isfile(COOKIE_FILE):
            os.remove(COOKIE_FILE)
    except OSError:
        pass


def log_status(text):
    STATE['status'] = text
    if STATE.get('hwnd') and STATE.get('status'):
        user32.SetDlgItemTextW(STATE['hwnd'], CID_STATUS, text)


def copy_to_clipboard(text):
    data = (text + '\0').encode('utf-16-le')
    if not user32.OpenClipboard(None):
        return False
    try:
        user32.EmptyClipboard()
        hmem = kernel32.GlobalAlloc(0x0002, len(data))
        if not hmem:
            return False
        ptr = kernel32.GlobalLock(hmem)
        if not ptr:
            kernel32.GlobalFree(hmem)
            return False
        ctypes.memmove(ptr, data, len(data))
        kernel32.GlobalUnlock(hmem)
        if not user32.SetClipboardData(13, hmem):
            kernel32.GlobalFree(hmem)
            return False
        return True
    finally:
        user32.CloseClipboard()


def msgbox(text, title=TITLE, flags=MB_OK | MB_ICONINFORMATION, owner=None):
    return user32.MessageBoxW(owner or STATE.get('hwnd') or None, text, title, flags)


def set_text(hwnd, text, cid=None):
    if cid is not None:
        user32.SetDlgItemTextW(hwnd, cid, text)
    else:
        user32.SetWindowTextW(hwnd, text)


def get_text(hwnd, cid=None, maxlen=2048):
    buf = ctypes.create_unicode_buffer(maxlen)
    if cid is None:
        user32.GetWindowTextW(hwnd, buf, maxlen)
    else:
        user32.GetDlgItemTextW(hwnd, cid, buf, maxlen)
    return buf.value


def make_ctrl(cls, text, style, x, y, w, h, parent, cid):
    return user32.CreateWindowExW(0, cls, text,
                                  WS_CHILD | WS_VISIBLE | style,
                                  x, y, w, h, parent, cid,
                                  kernel32.GetModuleHandleW(None), None)


def detect_base(argv):
    candidates = []
    for a in argv[1:]:
        if a.startswith('--url='):
            candidates.append(a.split('=', 1)[1])
        elif a.startswith('--port='):
            candidates.append('http://127.0.0.1:' + a.split('=', 1)[1])
    candidates += ['http://127.0.0.1:8080']
    cfg_dir = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), APP)
    for fp in [os.path.join(cfg_dir, 'desktop.json'),
               os.path.join(os.path.dirname(sys.executable), 'port.txt')]:
        try:
            s = open(fp, encoding='utf-8-sig').read().strip()
            digits = ''.join(ch for ch in s if ch.isdigit())
            if digits:
                candidates.append('http://127.0.0.1:' + str(int(digits[:5])))
        except (OSError, ValueError):
            pass
    for base in dict.fromkeys(candidates):
        STATE['base'] = base
        try:
            with OPENER.open(base + '/api/settings', timeout=2) as r:
                if r.status == 200:
                    return base
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                return base
        except (urllib.error.URLError, OSError, ValueError):
            continue
    return candidates[0] if candidates else 'http://127.0.0.1:8080'


def api(method, path, data=None, ctype=None, binary=False):
    url = STATE['base'] + path
    req = urllib.request.Request(url, data=data, method=method)
    if ctype:
        req.add_header('Content-Type', ctype)
    if not any(c.name == 'psauth' for c in JAR):
        token = load_saved_cookie()
        if token:
            req.add_header('Cookie', 'psauth=' + token)
    try:
        with OPENER.open(req, timeout=60) as resp:
            body = resp.read()
            if binary:
                return True, body, resp.headers
            try:
                return True, json.loads(body.decode('utf-8')), resp.headers
            except (UnicodeDecodeError, ValueError):
                return False, {'error': '服务返回内容无法解析'}, resp.headers
    except urllib.error.HTTPError as e:
        if e.code == 401:
            clear_saved_cookie()
            JAR.clear()
        body = e.read()
        try:
            obj = json.loads(body.decode('utf-8'))
        except (UnicodeDecodeError, ValueError):
            obj = {'error': '请求失败（HTTP %d）' % e.code}
        return False, obj, e.headers
    except (urllib.error.URLError, OSError) as e:
        return False, {'error': '无法连接本地服务：%s' % e}, None


def q(s):
    return urllib.parse.quote(str(s), safe='')


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def login_flow(owner):
    while True:
        pw = input_box(owner, '输入口令码', '请输入管理员或访客口令码：', '', password=True)
        if pw is None:
            return False
        JAR.clear()
        body = urllib.parse.urlencode({'k': pw}).encode('utf-8')
        op = urllib.request.build_opener(_NoRedirect(),
                                         urllib.request.HTTPCookieProcessor(JAR))
        req = urllib.request.Request(
            STATE['base'] + '/login', data=body, method='POST',
            headers={'Content-Type': 'application/x-www-form-urlencoded',
                     'User-Agent': 'PhoneShare-Native/8.3'})
        try:
            with op.open(req, timeout=15) as resp:
                status = resp.status
                resp.read()
        except urllib.error.HTTPError as e:
            status = e.code
            e.read()
        except (urllib.error.URLError, OSError) as e:
            msgbox('无法连接本地服务：%s' % e, TITLE, MB_OK | MB_ICONERROR, owner)
            return False
        has_auth = any(c.name == 'psauth' for c in JAR)
        if status in (200, 303) and has_auth:
            for c in JAR:
                if c.name == 'psauth':
                    save_cookie_value(c.value)
            log_status('已登录：' + STATE['base'])
            return True
        msgbox('登录失败：口令不正确或尝试次数过多', TITLE, MB_OK | MB_ICONWARNING, owner)
        if not pw:
            return False


def check_auth(owner):
    token = load_saved_cookie()
    if token and not any(c.name == 'psauth' for c in JAR):
        JAR.set_cookie(http.cookiejar.Cookie(
            version=0, name='psauth', value=token, port=None, port_specified=False,
            domain='127.0.0.1', domain_specified=True, domain_initial_dot=False,
            path='/', path_specified=True, secure=False, expires=None,
            discard=True, comment=None, comment_url=None, rest={}, rfc2109=False))
    ok, obj, _ = api('GET', '/api/settings')
    if ok and obj.get('ok'):
        return True
    ok2, obj2, _ = api('GET', '/api/list?path=')
    if ok2 and obj2.get('ok'):
        return True
    return login_flow(owner)


# ---------- 通用输入窗口 ----------
def input_box(owner, title, prompt, default='', password=False):
    result = {'value': None, 'done': False}
    h = [None]
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = user32.GetSysColorBrush(COLOR_WINDOW)
    WC.lpszClassName = 'PhoneShareInputDlg_' + uuid.uuid4().hex[:8]

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            make_ctrl('Static', prompt, SS_LEFT, 16, 14, 360, 26, hwnd, 0)
            style = ES_AUTOHSCROLL | (ES_PASSWORD if password else 0)
            ed = make_ctrl('Edit', default, WS_BORDER | WS_TABSTOP | style,
                           16, 44, 360, 28, hwnd, CID_INPUT_EDIT)
            make_ctrl('Button', '确定', BS_PUSHBUTTON | WS_TABSTOP,
                      210, 86, 80, 30, hwnd, CID_INPUT_OK)
            make_ctrl('Button', '取消', BS_PUSHBUTTON | WS_TABSTOP,
                      296, 86, 80, 30, hwnd, CID_INPUT_CANCEL)
            if FONT:
                user32.SendMessageW(ed, WM_SETFONT, FONT, 1)
            user32.SetFocus(ed)
            return 0
        if message == WM_COMMAND:
            cid = wparam & 0xFFFF
            if cid == CID_INPUT_OK:
                result['value'] = get_text(hwnd, CID_INPUT_EDIT)
                result['done'] = True
                user32.DestroyWindow(hwnd)
                return 0
            if cid == CID_INPUT_CANCEL or cid == 2:
                result['value'] = None
                result['done'] = True
                user32.DestroyWindow(hwnd)
                return 0
        if message == WM_CLOSE:
            result['value'] = None
            result['done'] = True
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY and STATE.get('hwnd'):
            user32.PostMessageW(STATE['hwnd'], WM_INPUT_DONE, 0, 0)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    WC.lpfnWndProc = proc
    user32.RegisterClassExW(ctypes.byref(WC))
    w, hgt = 400, 140
    x = (user32.GetSystemMetrics(0) - w) // 2
    y = (user32.GetSystemMetrics(1) - hgt) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, title,
                                  WS_OVERLAPPEDWINDOW,
                                  x, y, w, hgt, owner, None, WC.hInstance, None)
    if owner:
        user32.EnableWindow(owner, False)
    user32.ShowWindow(hwnd, SW_SHOW)
    m = MSG()
    while True:
        r = user32.GetMessageW(ctypes.byref(m), None, 0, 0)
        if r <= 0 or m.message == WM_INPUT_DONE:
            break
        user32.TranslateMessage(ctypes.byref(m))
        user32.DispatchMessageW(ctypes.byref(m))
    if owner:
        user32.EnableWindow(owner, True)
        user32.SetForegroundWindow(owner)
    return result['value']


def pick_files(owner):
    buf = ctypes.create_unicode_buffer(32768)
    ofn = OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
    ofn.hwndOwner = owner
    ofn.lpstrFilter = '所有文件\0*.*\0'
    ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
    ofn.nMaxFile = 32768
    ofn.Flags = OFN_FILEMUSTEXIST | OFN_ALLOWMULTISELECT | OFN_EXPLORER
    ofn.lpstrTitle = '选择要上传的文件'
    if not shell32.GetOpenFileNameW(ctypes.byref(ofn)):
        return []
    parts = buf.value.split('\0')
    if len(parts) <= 1:
        return [parts[0]] if parts[0] else []
    folder = parts[0]
    return [os.path.join(folder, p) for p in parts[1:] if p]


def pick_save_path(owner, default_name):
    buf = ctypes.create_unicode_buffer(1024)
    buf.value = default_name
    ofn = OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
    ofn.hwndOwner = owner
    ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
    ofn.nMaxFile = 1024
    ofn.Flags = OFN_PATHMUSTEXIST | OFN_OVERWRITEPROMPT
    ofn.lpstrTitle = '保存文件'
    if not shell32.GetSaveFileNameW(ctypes.byref(ofn)):
        return ''
    return buf.value


def pick_dir(owner, title='选择保存位置'):
    buf = ctypes.create_unicode_buffer(260)
    bi = BROWSEINFOW()
    bi.hwndOwner = owner
    bi.pszDisplayName = ctypes.cast(buf, wintypes.LPWSTR)
    bi.lpszTitle = title
    bi.ulFlags = BIF_RETURNONLYFSDIRS | BIF_NEWDIALOGSTYLE
    pidl = shell32.SHBrowseForFolderW(ctypes.byref(bi))
    if not pidl:
        return ''
    out = ctypes.create_unicode_buffer(1024)
    ok = shell32.SHGetPathFromIDListW(pidl, out)
    ole32.CoTaskMemFree(pidl)
    return out.value if ok else ''


# ---------- 列表呈现 ----------
def lv_send(msg, wparam=0, lparam=0):
    return user32.SendMessageW(STATE['list'], msg, wparam, lparam)


def init_columns():
    lv_send(LVM_SETEXTENDEDLISTVIEWSTYLE, 0,
            LVS_EX_FULLROWSELECT | LVS_EX_GRIDLINES | LVS_EX_DOUBLEBUFFER)
    cols = [('名称', 360), ('类型', 90), ('大小', 120), ('修改时间', 180), ('路径', 300)]
    buf = []
    for i, (name, width) in enumerate(cols):
        b = ctypes.create_unicode_buffer(name)
        buf.append(b)
        c = LVCOLUMNW()
        c.mask = LVCF_TEXT | LVCF_WIDTH | LVCF_SUBITEM
        c.cx = width
        c.iSubItem = i
        c.pszText = ctypes.cast(b, wintypes.LPWSTR)
        lv_send(LVM_INSERTCOLUMNW, i, ctypes.byref(c))
    STATE['col_texts'] = buf


def render_rows(rows):
    """rows: list of (name, kind, size_h, mtime_text, path_text, obj_dict)"""
    lv_send(LVM_DELETEALLITEMS)
    STATE['entries'] = [r[5] for r in rows]
    STATE['texts'] = []
    for idx, row in enumerate(rows):
        it = LVITEMW()
        it.mask = LVIF_TEXT | LVIF_PARAM
        it.iItem = idx
        b0 = ctypes.create_unicode_buffer(row[0])
        STATE['texts'].append(b0)
        it.pszText = ctypes.cast(b0, wintypes.LPWSTR)
        it.lParam = idx
        lv_send(LVM_INSERTITEMW, idx, ctypes.byref(it))
        for sub, val in enumerate(row[1:5], 1):
            b = ctypes.create_unicode_buffer(val)
            STATE['texts'].append(b)
            sub_it = LVITEMW()
            sub_it.mask = LVIF_TEXT
            sub_it.iItem = idx
            sub_it.iSubItem = sub
            sub_it.pszText = ctypes.cast(b, wintypes.LPWSTR)
            lv_send(LVM_SETITEMTEXTW, idx, ctypes.byref(sub_it))
    STATE['item_count'] = len(rows)
    log_status('共 %d 项 · %s' % (len(rows), STATE['view']))


def fmt_time(ts):
    try:
        return time.strftime('%Y-%m-%d %H:%M', time.localtime(int(ts)))
    except (ValueError, TypeError):
        return ''


def load_dir(rel=''):
    ok, obj, _ = api('GET', '/api/list?path=' + q(rel))
    if not ok or not obj.get('ok'):
        msgbox('打开目录失败：%s' % (obj.get('error') or '未知错误'),
               TITLE, MB_OK | MB_ICONWARNING)
        return
    STATE['cur'] = obj.get('path', '')
    STATE['view'] = 'files'
    rows = []
    for e in obj.get('entries', []):
        rows.append((e.get('name', ''), '文件夹' if e.get('type') == 'dir' else '文件',
                     '' if e.get('type') == 'dir' else e.get('size_h', ''),
                     fmt_time(e.get('mtime')), e.get('path', ''), e))
    render_rows(rows)
    set_text(STATE['hwnd'], STATE['cur'], CID_ADDR)
    update_toolbar()


def load_deleted():
    ok, obj, _ = api('GET', '/api/deleted')
    if not ok or not obj.get('ok'):
        msgbox('读取回收站失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    STATE['view'] = 'recycle'
    rows = []
    for e in obj.get('entries', []):
        rows.append((e.get('name', ''), '文件夹' if e.get('type') == 'dir' else '文件',
                     e.get('size_h', ''), e.get('deleted_at', ''), e.get('id', ''), e))
    render_rows(rows)
    set_text(STATE['hwnd'], '回收站（保留 %s 天，共 %s）'
             % (obj.get('retain_days', ''), obj.get('total_h', '')), CID_ADDR)
    update_toolbar()


def do_search():
    kw = input_box(STATE['hwnd'], '搜索文件', '输入文件名关键词：')
    if not kw:
        return
    ok, obj, _ = api('GET', '/api/search?q=' + q(kw) + '&limit=300')
    if not ok or not obj.get('ok'):
        msgbox('搜索失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    STATE['view'] = 'search'
    rows = []
    for e in obj.get('entries', []):
        rows.append((e.get('name', ''), '文件夹' if e.get('type') == 'dir' else '文件',
                     '' if e.get('type') == 'dir' else e.get('size_h', ''),
                     fmt_time(e.get('mtime')), e.get('path', ''), e))
    render_rows(rows)
    set_text(STATE['hwnd'], '搜索「%s」的结果' % kw, CID_ADDR)
    log_status('搜索「%s」：%d 条结果' % (kw, len(rows)))


def update_toolbar():
    rec = STATE['view'] == 'recycle'
    set_text(STATE['hwnd'], '还原', CID_RESTORE)
    set_text(STATE['hwnd'], '彻底删除', CID_PURGE)
    for cid, show in [(CID_RESTORE, rec), (CID_PURGE, rec),
                      (CID_UPLOAD, not rec), (CID_MKDIR, not rec),
                      (CID_DOWNLOAD, not rec), (CID_RENAME, not rec),
                      (CID_DELETE, not rec), (CID_SEARCH, not rec),
                      (CID_RECYCLE, not rec), (CID_UP, not rec),
                      (CID_OPEN, not rec)]:
        h = user32.GetDlgItem(STATE['hwnd'], cid)
        if h:
            user32.ShowWindow(h, SW_SHOW if show else SW_HIDE)


def selected_entry():
    idx = lv_send(LVM_GETNEXTITEM, -1, LVNI_SELECTED)
    if idx < 0 or idx >= len(STATE['entries']):
        return None
    return STATE['entries'][idx]


def do_upload():
    files = pick_files(STATE['hwnd'])
    if not files:
        return
    target = STATE['cur']
    done, fail = 0, 0
    for fp in files:
        name = os.path.basename(fp)
        log_status('上传中：%s' % name)
        try:
            with open(fp, 'rb') as f:
                data = f.read()
        except OSError as e:
            msgbox('读取文件失败：%s\n%s' % (name, e), TITLE, MB_OK | MB_ICONWARNING)
            fail += 1
            continue
        ok, obj, _ = api('POST', '/api/upload?path=%s&name=%s' % (q(target), q(name)),
                         data=data, ctype='application/octet-stream')
        if ok and obj.get('ok'):
            done += 1
        else:
            fail += 1
            msgbox('上传失败：%s\n%s' % (name, obj.get('error', '未知错误')),
                   TITLE, MB_OK | MB_ICONWARNING)
    if STATE['view'] == 'files':
        load_dir(STATE['cur'])
    log_status('上传完成：成功 %d 个，失败 %d 个' % (done, fail))


def do_download(open_with=False):
    e = selected_entry()
    if not e or e.get('type') == 'dir':
        msgbox('请先选中一个文件', TITLE, MB_OK | MB_ICONWARNING)
        return
    rel = e.get('path') or e.get('name')
    ok, obj, _ = api('POST', '/api/download',
                     data=json.dumps({'paths': [rel]}).encode('utf-8'),
                     ctype='application/json')
    if not ok or not obj.get('ok'):
        msgbox('获取下载地址失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    url = obj.get('url', '')
    name = obj.get('name') or os.path.basename(rel)
    log_status('下载中：%s' % name)
    ok2, body, _ = api('GET', url, binary=True)
    if not ok2:
        msgbox('下载失败：%s' % body, TITLE, MB_OK | MB_ICONWARNING)
        return
    if open_with:
        preview = os.path.join(os.environ.get('TEMP', os.path.expanduser('~')),
                               '手机互传预览')
        os.makedirs(preview, exist_ok=True)
        local = os.path.join(preview, name)
    else:
        folder = pick_dir(STATE['hwnd'], '选择保存位置')
        if not folder:
            return
        local = os.path.join(folder, name)
    try:
        with open(local, 'wb') as f:
            f.write(body)
    except OSError as ex:
        msgbox('保存文件失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
        return
    if open_with:
        try:
            os.startfile(local)
        except OSError as ex:
            msgbox('无法用系统程序打开：%s\n文件已保存到：%s' % (ex, local),
                   TITLE, MB_OK | MB_ICONWARNING)
        log_status('已用系统程序打开：%s' % name)
    else:
        log_status('已保存：%s' % local)


def do_mkdir():
    name = input_box(STATE['hwnd'], '新建文件夹', '输入文件夹名称：')
    if not name:
        return
    ok, obj, _ = api('POST', '/api/mkdir?path=%s&name=%s' % (q(STATE['cur']), q(name)))
    if not ok or not obj.get('ok'):
        msgbox('新建文件夹失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    load_dir(STATE['cur'])


def do_rename():
    e = selected_entry()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    cur_name = e.get('name', '')
    new_name = input_box(STATE['hwnd'], '重命名', '输入新名称：', cur_name)
    if not new_name or new_name == cur_name:
        return
    p = e.get('path') or (STATE['cur'].rstrip('/\\') + '/' + cur_name)
    parent = p.rsplit('/', 1)[0] if '/' in p else ''
    ok, obj, _ = api('POST', '/api/rename?path=%s&to=%s' % (q(parent), q(new_name)))
    if not ok or not obj.get('ok'):
        msgbox('重命名失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    load_dir(STATE['cur'])


def do_delete():
    e = selected_entry()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    name = e.get('name', '')
    ans = input_box(STATE['hwnd'], '删除确认',
                    '删除会移入回收站。请手打「删除」两个字确认：\n%s' % name)
    if ans != '删除':
        return
    rel = e.get('path') or name
    ok, obj, _ = api('POST', '/api/delete?path=%s&confirm=%s' % (q(rel), q('删除')))
    if not ok or not obj.get('ok'):
        msgbox('删除失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    load_dir(STATE['cur'])


def do_restore():
    e = selected_entry()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    ok, obj, _ = api('POST', '/api/restore?id=' + q(e.get('id', '')))
    if not ok or not obj.get('ok'):
        msgbox('还原失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    load_deleted()
    log_status('已还原：%s' % obj.get('restored', ''))


def do_purge():
    e = selected_entry()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    ans = input_box(STATE['hwnd'], '彻底删除',
                    '彻底删除后无法恢复。请手打「删除」两个字确认：\n%s' % e.get('name', ''))
    if ans != '删除':
        return
    ok, obj, _ = api('POST', '/api/purge?id=%s&confirm=%s' % (q(e.get('id', '')), q('删除')))
    if not ok or not obj.get('ok'):
        msgbox('彻底删除失败：%s' % obj.get('error'), TITLE, MB_OK | MB_ICONWARNING)
        return
    load_deleted()


def do_double_click():
    e = selected_entry()
    if not e:
        return
    if STATE['view'] == 'recycle':
        return
    if e.get('type') == 'dir':
        load_dir(e.get('path') or e.get('name', ''))
    else:
        do_download(open_with=True)


# ---------- 后台设置窗口 ----------
def settings_window(owner):
    ok, st, _ = api('GET', '/api/settings')
    ok2, sh, _ = api('GET', '/api/share_info')
    if not ok or not st.get('ok'):
        msgbox('读取后台设置失败：%s' % st.get('error'), TITLE, MB_OK | MB_ICONWARNING, owner)
        return
    public = sh.get('public', '') if ok2 and sh.get('ok') else ''
    port = sh.get('port', '') if ok2 and sh.get('ok') else ''
    lan = 'http://127.0.0.1:%s' % port if port else STATE['base']
    summary = ('本机端口：%s\n'
               '局域网地址：%s\n'
               '公网地址：%s\n'
               '管理员口令：%s\n'
               '访客口令：%s\n'
               '连续输错上限：%s 次，封禁 %s 秒'
               % (port or '未知', lan, public or '未开启',
                  '已设置' if st.get('has_token') else '未设置',
                  '已设置' if st.get('has_guest') else '未设置',
                  st.get('maxfails', ''), st.get('locksec', '')))
    res = {'refresh': False}
    W = 520
    H = 330
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = user32.GetSysColorBrush(COLOR_WINDOW)
    WC.lpszClassName = 'PhoneShareSettingsDlg_' + uuid.uuid4().hex[:8]

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            make_ctrl('Static', summary, SS_LEFT, 16, 12, 480, 150, hwnd, 0)
            make_ctrl('Button', '修改口令', BS_PUSHBUTTON, 16, 170, 110, 32, hwnd, CID_SET_PW)
            make_ctrl('Button', '保存公网二维码', BS_PUSHBUTTON, 136, 170, 150, 32, hwnd, CID_SET_QR)
            make_ctrl('Button', '复制本机地址', BS_PUSHBUTTON, 296, 170, 130, 32, hwnd, CID_SET_COPY)
            make_ctrl('Button', '刷新', BS_PUSHBUTTON, 436, 170, 60, 32, hwnd, CID_SET_REFRESH)
            make_ctrl('Button', '关闭', BS_PUSHBUTTON, 396, 270, 100, 32, hwnd, CID_SET_CLOSE)
            return 0
        if message == WM_COMMAND:
            cid = wparam & 0xFFFF
            if cid in (CID_SET_CLOSE, 2):
                user32.DestroyWindow(hwnd)
                return 0
            if cid == CID_SET_REFRESH:
                res['refresh'] = True
                user32.DestroyWindow(hwnd)
                return 0
            if cid == CID_SET_COPY:
                if copy_to_clipboard(public or lan):
                    msgbox('已复制地址', TITLE, MB_OK | MB_ICONINFORMATION, hwnd)
                else:
                    msgbox('复制失败，请手动选择：\n%s' % (public or lan),
                           TITLE, MB_OK | MB_ICONWARNING, hwnd)
                return 0
            if cid == CID_SET_QR:
                target = public or lan
                okq, png, _ = api('GET', '/api/qr?text=' + q(target), binary=True)
                if not okq:
                    msgbox('生成二维码失败', TITLE, MB_OK | MB_ICONWARNING, hwnd)
                    return 0
                path = pick_save_path(hwnd, '手机互传-二维码.png')
                if path:
                    try:
                        with open(path, 'wb') as f:
                            f.write(png)
                        msgbox('二维码已保存：%s' % path, TITLE, MB_OK | MB_ICONINFORMATION, hwnd)
                    except OSError as ex:
                        msgbox('保存失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING, hwnd)
                return 0
            if cid == CID_SET_PW:
                cur = input_box(hwnd, '修改口令', '请输入当前管理员口令：', '', password=True)
                if not cur:
                    return 0
                new = input_box(hwnd, '修改口令', '请输入新口令（至少 8 位）：', '', password=True)
                if not new:
                    return 0
                okp, obj, _ = api('POST', '/api/settings_set?field=%s&value=%s&confirm=%s'
                                  % (q('口令码'), q(new), q(cur)))
                msgbox('修改成功，请用新口令登录桌面端' if okp and obj.get('ok')
                       else '修改失败：%s' % obj.get('error'),
                       TITLE, MB_OK | (MB_ICONINFORMATION if okp and obj.get('ok') else MB_ICONWARNING), hwnd)
                return 0
        if message == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY and STATE.get('hwnd'):
            user32.PostMessageW(STATE['hwnd'], WM_SETTINGS_DONE, 0, 0)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    WC.lpfnWndProc = proc
    user32.RegisterClassExW(ctypes.byref(WC))
    x = (user32.GetSystemMetrics(0) - W) // 2
    y = (user32.GetSystemMetrics(1) - H) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, '后台设置',
                                  WS_OVERLAPPEDWINDOW,
                                  x, y, W, H, owner, None, WC.hInstance, None)
    user32.EnableWindow(owner, False)
    user32.ShowWindow(hwnd, SW_SHOW)
    m = MSG()
    while True:
        r = user32.GetMessageW(ctypes.byref(m), None, 0, 0)
        if r <= 0 or m.message == WM_SETTINGS_DONE:
            break
        user32.TranslateMessage(ctypes.byref(m))
        user32.DispatchMessageW(ctypes.byref(m))
    user32.EnableWindow(owner, True)
    user32.SetForegroundWindow(owner)
    if res['refresh']:
        settings_window(owner)


def button_width(text):
    """按文字实际宽度计算按钮宽度，避免中文按钮文字被裁切或相互重叠。"""
    return max(72, sum(14 if ord(ch) > 127 else 8 for ch in text) + 28)


def relayout(hwnd):
    """以客户区真实尺寸重排全部控件；不依赖 WM_SIZE 的 wParam/lParam。"""
    if not STATE.get('addr') or not STATE.get('list') or not STATE.get('status'):
        return
    r = RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(r)):
        return
    cw, ch = r.right - r.left, r.bottom - r.top
    if cw < 240 or ch < 160:
        return
    gap, btn_h = 8, 34
    x, y, row_h = 10, 10, btn_h
    for cid, h, text in STATE.get('buttons', []):
        bw = button_width(text)
        if x + bw > cw - 10 and x > 10:
            x = 10
            y += btn_h + 6
            row_h += btn_h + 6
        user32.MoveWindow(h, x, y, bw, btn_h, True)
        x += bw + gap
    toolbar_h = row_h + 8
    addr_y = toolbar_h
    list_y = addr_y + 38
    status_h = 26
    status_y = max(list_y + 60, ch - status_h)
    inner_w = max(200, cw - 20)
    user32.MoveWindow(STATE['addr'], 10, addr_y, inner_w, 28, True)
    user32.MoveWindow(STATE['list'], 10, list_y, inner_w, max(80, status_y - list_y - 6), True)
    user32.MoveWindow(STATE['status'], 10, status_y, inner_w, status_h, True)


# ---------- 主窗口过程 ----------
@WNDPROC
def main_proc(hwnd, message, wparam, lparam):
    if message == WM_CREATE:
        STATE['hwnd'] = hwnd
        buttons = [
            ('上传', CID_UPLOAD), ('新建文件夹', CID_MKDIR),
            ('下载', CID_DOWNLOAD), ('用系统程序打开', CID_OPEN),
            ('重命名', CID_RENAME), ('删除', CID_DELETE),
            ('搜索', CID_SEARCH), ('回收站', CID_RECYCLE),
            ('后台设置', CID_SETTINGS), ('上级', CID_UP),
            ('还原', CID_RESTORE), ('彻底删除', CID_PURGE),
            ('网页版', CID_WEB),
        ]
        STATE['buttons'] = []
        for text, cid in buttons:
            h = make_ctrl('Button', text, BS_PUSHBUTTON | WS_TABSTOP, 0, 0, 80, 34, hwnd, cid)
            if FONT:
                user32.SendMessageW(h, WM_SETFONT, FONT, 1)
            STATE['buttons'].append((cid, h, text))
        addr = make_ctrl('Edit', '', WS_BORDER | WS_TABSTOP | ES_AUTOHSCROLL,
                         10, 54, 1206, 28, hwnd, CID_ADDR)
        lv = make_ctrl('SysListView32', '', LVS_REPORT | LVS_SINGLESEL | LVS_SHOWSELALWAYS |
                       WS_BORDER | WS_TABSTOP | WS_VSCROLL, 10, 92, 1206, 500, hwnd, CID_LIST)
        status = make_ctrl('Static', '准备就绪', SS_LEFT, 10, 602, 1206, 24, hwnd, CID_STATUS)
        for h in (addr, lv, status):
            if FONT:
                user32.SendMessageW(h, WM_SETFONT, FONT, 1)
        STATE['addr'] = addr
        STATE['list'] = lv
        STATE['status'] = status
        init_columns()
        relayout(hwnd)
        return 0

    if message == WM_SIZE:
        if wparam != 1:  # SIZE_MINIMIZED
            relayout(hwnd)
        return 0

    if message == WM_COMMAND:
        cid = wparam & 0xFFFF
        code = (wparam >> 16) & 0xFFFF
        handlers = {
            CID_UPLOAD: do_upload,
            CID_MKDIR: do_mkdir,
            CID_DOWNLOAD: lambda: do_download(False),
            CID_OPEN: lambda: do_download(True),
            CID_RENAME: do_rename,
            CID_DELETE: do_delete,
            CID_REFRESH: lambda: (load_deleted() if STATE['view'] == 'recycle' else load_dir(STATE['cur'])),
            CID_SEARCH: do_search,
            CID_RECYCLE: load_deleted,
            CID_SETTINGS: lambda: settings_window(STATE['hwnd']),
            CID_UP: lambda: load_dir(STATE['cur'].rsplit('/', 1)[0] if '/' in STATE['cur'] else ''),
            CID_RESTORE: do_restore,
            CID_PURGE: do_purge,
            CID_WEB: lambda: os.startfile(STATE['base'] + '/'),
        }
        if cid == CID_ADDR and code == 1:
            load_dir(get_text(STATE['hwnd'], CID_ADDR).strip())
            return 0
        fn = handlers.get(cid)
        if fn:
            try:
                fn()
            except Exception as ex:
                msgbox('操作出错：%s' % ex, TITLE, MB_OK | MB_ICONERROR)
            return 0
        return 0

    if message == WM_NOTIFY:
        hdr = ctypes.cast(lparam, ctypes.POINTER(NMHDR)).contents
        if hdr.code == NM_DBLCLK:
            do_double_click()
            return 0
        return 0

    if message in (WM_INPUT_DONE, WM_SETTINGS_DONE):
        return 0

    if message == WM_CLOSE:
        user32.DestroyWindow(hwnd)
        return 0

    if message == WM_DESTROY:
        user32.PostQuitMessage(0)
        return 0

    return user32.DefWindowProcW(hwnd, message, wparam, lparam)


def LOWORD(v):
    return v & 0xFFFF


def HIWORD(v):
    return (v >> 16) & 0xFFFF


def main():
    detect_base(sys.argv)
    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.hInstance = kernel32.GetModuleHandleW(None)
    wc.lpfnWndProc = main_proc
    wc.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    wc.hbrBackground = user32.GetSysColorBrush(COLOR_WINDOW)
    wc.lpszClassName = 'PhoneShareNativeMain'
    wc.hIcon = user32.LoadIconW(None, wintypes.LPCWSTR(IDI_APPLICATION))
    user32.RegisterClassExW(ctypes.byref(wc))

    w, h = 1240, 720
    x = (user32.GetSystemMetrics(0) - w) // 2
    y = (user32.GetSystemMetrics(1) - h) // 2
    hwnd = user32.CreateWindowExW(0, wc.lpszClassName, TITLE + ' v' + VER,
                                  WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                                  x, y, w, h, None, None, wc.hInstance, None)
    if not hwnd:
        msgbox('创建原生窗口失败', TITLE, MB_OK | MB_ICONERROR)
        return 1
    user32.ShowWindow(hwnd, SW_SHOW)
    if not check_auth(hwnd):
        return 0
    load_dir('')
    user32.SetForegroundWindow(hwnd)

    m = MSG()
    while user32.GetMessageW(ctypes.byref(m), None, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(m))
        user32.DispatchMessageW(ctypes.byref(m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
