#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手机互传 原生桌面版 v8.4 —— 纯 Win32 主窗口（不依赖浏览器 / WebView2）

复用本地 8080 服务接口，提供与网页端一致的功能视图：
文件、分享、通知、群聊、设备、版本更新、后台设置。
手机端与网页端继续使用 serve.py 自带界面。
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
VER = '8.4'
TITLE = '手机互传 · 桌面版'

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
shell32 = ctypes.windll.shell32
kernel32 = ctypes.windll.kernel32
ole32 = ctypes.windll.ole32
comdlg32 = ctypes.windll.comdlg32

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

APIS = [
    (user32.RegisterClassExW, [PVOID], wintypes.ATOM),
    (user32.CreateWindowExW, [DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, DWORD,
                              INT, INT, INT, INT, HWND, PVOID, HINSTANCE, PVOID], HWND),
    (user32.DefWindowProcW, [HWND, UINT, WPARAM, LPARAM], LRESULT),
    (user32.SendMessageW, [HWND, UINT, WPARAM, PVOID], LRESULT),
    (user32.PostMessageW, [HWND, UINT, WPARAM, LPARAM], BOOL),
    (user32.SetWindowTextW, [HWND, wintypes.LPCWSTR], BOOL),
    (user32.GetWindowTextW, [HWND, wintypes.LPWSTR, INT], INT),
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
    (user32.FillRect, [PVOID, PVOID, HBRUSH], INT),
    (user32.BeginPaint, [HWND, PVOID], PVOID),
    (user32.EndPaint, [HWND, PVOID], BOOL),
    (user32.SetForegroundWindow, [HWND], BOOL),
    (user32.IsWindowVisible, [HWND], BOOL),
    (user32.OpenClipboard, [HWND], BOOL),
    (user32.EmptyClipboard, [], BOOL),
    (user32.SetClipboardData, [UINT, PVOID], PVOID),
    (user32.CloseClipboard, [], BOOL),
    (gdi32.CreateFontIndirectW, [PVOID], PVOID),
    (gdi32.GetTextExtentPoint32W, [PVOID, wintypes.LPCWSTR, INT, PVOID], BOOL),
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


class PAINTSTRUCT(ctypes.Structure):
    _fields_ = [('hdc', PVOID), ('fErase', BOOL), ('rcPaint', RECT),
                ('fRestore', BOOL), ('fIncUpdate', BOOL), ('rgbReserved', wintypes.BYTE * 32)]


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
BS_PUSHBUTTON = 0x00000000
ES_AUTOHSCROLL = 0x00000080
ES_PASSWORD = 0x00000020
ES_MULTILINE = 0x00000004
ES_READONLY = 0x00000800
ES_WANTRETURN = 0x00001000
SS_LEFT = 0x00000000
LBS_NOTIFY = 0x0001
LBS_SORT = 0x0002
LB_ADDSTRING = 0x0180
LB_RESETCONTENT = 0x0184
LB_SETCURSEL = 0x0186
LB_GETCURSEL = 0x0188
LB_GETTEXT = 0x0189
LB_GETCOUNT = 0x018B
LB_GETITEMDATA = 0x0199
LB_SETITEMDATA = 0x019A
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
LVM_DELETEITEM = 0x1008
LVM_DELETEALLITEMS = 0x1009
LVM_GETNEXTITEM = 0x100C
LVM_SETEXTENDEDLISTVIEWSTYLE = 0x1036
# Unicode 版消息号；0x1005/0x1006/0x1007/0x101B/0x102E 是 ANSI 版，会导致中文乱码
LVM_GETITEMW = 0x104B
LVM_SETITEMW = 0x104C
LVM_INSERTITEMW = 0x104D
LVM_INSERTCOLUMNW = 0x1061
LVM_SETITEMTEXTW = 0x1074
LVM_SETUNICODEFORMAT = 0x2005
LVNI_SELECTED = 0x0002
LVIF_TEXT = 0x0001
LVIF_PARAM = 0x0004
WM_CREATE = 0x0001
WM_ERASEBKGND = 0x000A
WM_PAINT = 0x000F
WM_DESTROY = 0x0002
WM_SIZE = 0x0005
WM_CLOSE = 0x0010
WM_SETTEXT = 0x000C
WM_GETTEXT = 0x000D
WM_SETFONT = 0x0030
WM_COMMAND = 0x0111
WM_NOTIFY = 0x004E
WM_USER = 0x0400
WM_INPUT_DONE = WM_USER + 91
EM_SETSEL = 0x00B1
EM_REPLACESEL = 0x00C2
EM_SETREADONLY = 0x00CF
NM_DBLCLK = -3
MB_OK = 0x00000000
MB_ICONINFORMATION = 0x00000040
MB_ICONWARNING = 0x00000030
MB_ICONERROR = 0x00000010
SW_SHOW = 5
SW_HIDE = 0
SW_RESTORE = 9
COLOR_WINDOW = 5
IDI_APPLICATION = 32512
IDC_ARROW = 32512
BIF_RETURNONLYFSDIRS = 0x0001
OFN_FILEMUSTEXIST = 0x00001000
OFN_HIDEREADONLY = 0x00000004
OFN_OVERWRITEPROMPT = 0x00000002

_lf = LOGFONTW()
_lf.lfHeight = -14
_lf.lfWeight = 400
_lf.lfCharSet = 1
_lf.lfFaceName = 'Microsoft YaHei UI'
FONT = gdi32.CreateFontIndirectW(ctypes.byref(_lf))
BG_BRUSH = user32.GetSysColorBrush(COLOR_WINDOW)

# ---------- 控件编号 ----------
CID_NAV_FILES, CID_NAV_SHARE, CID_NAV_NOTICE, CID_NAV_CHAT, CID_NAV_DEV, CID_NAV_ABOUT, CID_NAV_ADMIN = range(20001, 20008)
CID_UPLOAD, CID_MKDIR, CID_DOWNLOAD, CID_OPEN, CID_RENAME, CID_DELETE = 1001, 1002, 1003, 1004, 1005, 1006
CID_SEARCH, CID_RECYCLE, CID_UP, CID_RESTORE, CID_PURGE, CID_ALL, CID_ZIP, CID_REFRESH = 1007, 1008, 1009, 1010, 1011, 1015, 1016, 1017
CID_ADDR, CID_STATUS, CID_LIST = 1020, 1021, 1030
CID_INPUT_EDIT, CID_INPUT_OK, CID_INPUT_CANCEL = 1101, 1102, 1103
CID_S_COPY, CID_S_QR, CID_S_GENPWD, CID_S_COPYPWD, CID_S_WEB, CID_S_SMB, CID_S_REFRESH = 2101, 2102, 2103, 2104, 2105, 2106, 2107
CID_S_INFO = 2110
CID_N_APPROVE, CID_N_REJECT, CID_N_SEEN, CID_N_REFRESH, CID_N_CLEAR = 2201, 2202, 2203, 2204, 2205
CID_N_LIST, CID_N_DELREQ = 2210, 2211
CID_C_SEND, CID_C_REFRESH, CID_C_GRPADD, CID_C_GRPRENAME, CID_C_GRPDEL = 2301, 2302, 2303, 2304, 2305
CID_C_CLEAR, CID_C_MEMADD, CID_C_MEMDEL, CID_C_IMG = 2306, 2307, 2308, 2309
CID_C_SCOPE, CID_C_MSG, CID_C_INPUT, CID_C_MSGS, CID_C_GROUPS = 2310, 2311, 2312, 2313, 2314
CID_D_APPROVE, CID_D_DENY, CID_D_NOTE, CID_D_PIN, CID_D_STRICT = 2401, 2402, 2403, 2404, 2405
CID_D_UNBAN, CID_D_BAN, CID_D_REFRESH = 2406, 2407, 2408
CID_D_LIST, CID_D_BANS = 2410, 2411
CID_A_CHECK, CID_A_HOME, CID_A_USAGE = 2501, 2502, 2503
CID_A_INFO = 2510
CID_M_PW, CID_M_GUEST, CID_M_BANCFG, CID_M_LOCK, CID_M_UNLOCK = 2601, 2602, 2603, 2604, 2605
CID_M_CACHE, CID_M_DIAG, CID_M_REFRESH = 2606, 2607, 2608
CID_M_INFO = 2610

NAV = [
    ('文件', CID_NAV_FILES), ('分享', CID_NAV_SHARE), ('通知', CID_NAV_NOTICE),
    ('群聊', CID_NAV_CHAT), ('设备', CID_NAV_DEV), ('版本更新', CID_NAV_ABOUT),
    ('后台设置', CID_NAV_ADMIN),
]
VIEW_OF_NAV = {cid: name for name, cid in
               [('files', CID_NAV_FILES), ('share', CID_NAV_SHARE), ('notice', CID_NAV_NOTICE),
                ('chat', CID_NAV_CHAT), ('devices', CID_NAV_DEV), ('about', CID_NAV_ABOUT),
                ('admin', CID_NAV_ADMIN)]}

CFG_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), APP)
COOKIE_FILE = os.path.join(CFG_DIR, '.native_cookie')
DEVID_FILE = os.path.join(CFG_DIR, '.native_devid')

STATE = {
    'base': 'http://127.0.0.1:8080',
    'hwnd': None, 'view': 'files', 'file_mode': 'files',
    'cur': '', 'entries': [], 'texts': [],
    'nav': [], 'reg': {}, 'active': None,
    'devid': '', 'chats': [], 'groups': [], 'devs': [], 'delreq': [], 'notes': [],
    'scope': '', 'scope_names': [],
}
JAR = http.cookiejar.CookieJar()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(JAR),
    urllib.request.HTTPSHandler(context=None),
)
OPENER.addheaders = [('User-Agent', 'PhoneShare-Native/8.4')]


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


def load_devid():
    try:
        with open(DEVID_FILE, encoding='utf-8') as f:
            v = f.read().strip()
        if len(v) == 32 and all(c in '0123456789abcdef' for c in v):
            return v
    except OSError:
        pass
    v = uuid.uuid4().hex
    try:
        os.makedirs(CFG_DIR, exist_ok=True)
        with open(DEVID_FILE, 'w', encoding='utf-8') as f:
            f.write(v)
    except OSError:
        pass
    return v


def log_status(text):
    if STATE.get('hwnd') and STATE.get('active'):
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


def get_text(hwnd, cid=None, maxlen=4096):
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
            candidates.append(a[6:].rstrip('/'))
    cfg_dir = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), APP)
    for fp in [os.path.join(cfg_dir, 'desktop.json'),
               os.path.join(os.path.dirname(sys.executable), 'port.txt')]:
        try:
            with open(fp, encoding='utf-8') as f:
                obj = json.load(f) if fp.endswith('.json') else {}
            if isinstance(obj, dict) and obj.get('port'):
                candidates.append('http://127.0.0.1:%s' % obj['port'])
            else:
                s = f.read().strip()
                if s.isdigit():
                    candidates.append('http://127.0.0.1:' + s)
        except Exception:
            pass
    candidates += ['http://127.0.0.1:8080', 'http://127.0.0.1:8081', 'http://127.0.0.1:8082']
    for base in dict.fromkeys(candidates):
        STATE['base'] = base
        JAR.clear()
        try:
            with urllib.request.urlopen(base + '/api/settings', timeout=1.5) as r:
                if r.status == 200:
                    return base
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                return base
        except Exception:
            pass
    return STATE['base']


def api(method, path, data=None, ctype=None, binary=False):
    url = STATE['base'] + path
    req = urllib.request.Request(url, data=data, method=method)
    if ctype:
        req.add_header('Content-Type', ctype)
    parts = ['psdev=' + STATE['devid']]
    auth = next((c.value for c in JAR if c.name == 'psauth'), '') or load_saved_cookie()
    if auth:
        parts.append('psauth=' + auth)
    req.add_header('Cookie', '; '.join(parts))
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


def post(path, **kwargs):
    return api('POST', path, data=urllib.parse.urlencode(kwargs).encode('utf-8'),
               ctype='application/x-www-form-urlencoded')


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
                     'User-Agent': 'PhoneShare-Native/8.4'})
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
    result = {'value': None}
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = user32.GetSysColorBrush(COLOR_WINDOW)
    WC.lpszClassName = 'PhoneShareInputDlg_' + uuid.uuid4().hex[:8]

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            make_ctrl('Static', prompt, SS_LEFT, 16, 14, 380, 46, hwnd, 0)
            style = ES_AUTOHSCROLL | (ES_PASSWORD if password else 0)
            ed = make_ctrl('Edit', default, WS_BORDER | WS_TABSTOP | style,
                           16, 66, 380, 28, hwnd, CID_INPUT_EDIT)
            make_ctrl('Button', '确定', BS_PUSHBUTTON | WS_TABSTOP,
                      210, 104, 86, 30, hwnd, CID_INPUT_OK)
            make_ctrl('Button', '取消', BS_PUSHBUTTON | WS_TABSTOP,
                      306, 104, 86, 30, hwnd, CID_INPUT_CANCEL)
            if FONT:
                user32.SendMessageW(ed, WM_SETFONT, FONT, 1)
            user32.SetFocus(ed)
            return 0
        if message == WM_COMMAND:
            cid = wparam & 0xFFFF
            if cid == CID_INPUT_OK:
                result['value'] = get_text(hwnd, CID_INPUT_EDIT)
                user32.DestroyWindow(hwnd)
                return 0
            if cid in (CID_INPUT_CANCEL, 2):
                result['value'] = None
                user32.DestroyWindow(hwnd)
                return 0
        if message == WM_CLOSE:
            result['value'] = None
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY and STATE.get('hwnd'):
            user32.PostMessageW(STATE['hwnd'], WM_INPUT_DONE, 0, 0)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    WC.lpfnWndProc = proc
    user32.RegisterClassExW(ctypes.byref(WC))
    w, hgt = 420, 156
    x = (user32.GetSystemMetrics(0) - w) // 2
    y = (user32.GetSystemMetrics(1) - hgt) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, title,
                                  WS_OVERLAPPEDWINDOW, x, y, w, hgt, owner, None, WC.hInstance, None)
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
    ofn.lpstrFile = buf
    ofn.nMaxFile = 32768
    ofn.lpstrFilter = '所有文件\0*.*\0'
    ofn.Flags = OFN_FILEMUSTEXIST | OFN_HIDEREADONLY
    if not comdlg32.GetOpenFileNameW(ctypes.byref(ofn)):
        return []
    raw = buf.value.split('\0')
    first = raw[0]
    folder = os.path.dirname(first)
    return [first] + [os.path.join(folder, x) for x in raw[1:] if x]


def pick_save_path(owner, default_name):
    buf = ctypes.create_unicode_buffer(default_name + '\0' * 512)
    ofn = OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
    ofn.hwndOwner = owner
    ofn.lpstrFile = buf
    ofn.nMaxFile = 1024
    ofn.lpstrDefExt = ''
    ofn.Flags = OFN_HIDEREADONLY | OFN_OVERWRITEPROMPT
    return buf.value if comdlg32.GetSaveFileNameW(ctypes.byref(ofn)) else ''


def pick_dir(owner, title='选择保存位置'):
    bi = BROWSEINFOW()
    bi.hwndOwner = owner
    bi.lpszTitle = title
    bi.ulFlags = BIF_RETURNONLYFSDIRS
    pidl = shell32.SHBrowseForFolderW(ctypes.byref(bi))
    if not pidl:
        return ''
    buf = ctypes.create_unicode_buffer(1024)
    ok = shell32.SHGetPathFromIDListW(pidl, buf)
    ole32.CoTaskMemFree(pidl)
    return buf.value if ok else ''


# ---------- 列表控件工具 ----------
def lv_send(lv, msg, wparam=0, lparam=0):
    return user32.SendMessageW(lv, msg, wparam, lparam)


def make_lv(parent, cid, cols):
    lv = make_ctrl('SysListView32', '', LVS_REPORT | LVS_SINGLESEL | LVS_SHOWSELALWAYS |
                   WS_BORDER | WS_TABSTOP | WS_VSCROLL, 0, 0, 400, 200, parent, cid)
    if FONT:
        user32.SendMessageW(lv, WM_SETFONT, FONT, 1)
    lv_send(lv, LVM_SETUNICODEFORMAT, 1, 0)
    ex = LVS_EX_FULLROWSELECT | LVS_EX_GRIDLINES | LVS_EX_DOUBLEBUFFER
    lv_send(lv, LVM_SETEXTENDEDLISTVIEWSTYLE, ex, ex)
    bufs = []
    for i, (name, width) in enumerate(cols):
        b = ctypes.create_unicode_buffer(name)
        bufs.append(b)
        c = LVCOLUMNW()
        c.mask = LVCF_TEXT | LVCF_WIDTH | LVCF_SUBITEM
        c.cx = width
        c.iSubItem = i
        c.pszText = ctypes.cast(b, wintypes.LPWSTR)
        lv_send(lv, LVM_INSERTCOLUMNW, i, ctypes.byref(c))
    STATE['texts'] = bufs
    return lv


def fill_lv(lv, rows):
    """rows: 二维字符串列表，首列为主项文本"""
    lv_send(lv, LVM_DELETEALLITEMS)
    bufs = []
    for idx, row in enumerate(rows):
        vals = [str(x) for x in row]
        it = LVITEMW()
        it.mask = LVIF_TEXT | LVIF_PARAM
        it.iItem = idx
        b0 = ctypes.create_unicode_buffer(vals[0])
        bufs.append(b0)
        it.pszText = ctypes.cast(b0, wintypes.LPWSTR)
        it.lParam = idx
        lv_send(lv, LVM_INSERTITEMW, idx, ctypes.byref(it))
        for sub, val in enumerate(vals[1:], 1):
            b = ctypes.create_unicode_buffer(val)
            bufs.append(b)
            sub_it = LVITEMW()
            sub_it.mask = LVIF_TEXT
            sub_it.iItem = idx
            sub_it.iSubItem = sub
            sub_it.pszText = ctypes.cast(b, wintypes.LPWSTR)
            lv_send(lv, LVM_SETITEMTEXTW, idx, ctypes.byref(sub_it))
    STATE['texts'] = bufs
    return len(rows)


def lv_selected(lv, items):
    idx = lv_send(lv, LVM_GETNEXTITEM, -1, LVNI_SELECTED)
    if idx < 0 or idx >= len(items):
        return None
    return items[idx]


def fmt_time(ts):
    try:
        return time.strftime('%Y-%m-%d %H:%M', time.localtime(int(ts)))
    except (ValueError, TypeError):
        return ''


def set_edit_text(cid, text):
    h = user32.GetDlgItem(STATE['hwnd'], cid)
    if h:
        user32.SetWindowTextW(h, text)


def append_edit_text(cid, text):
    h = user32.GetDlgItem(STATE['hwnd'], cid)
    if h:
        user32.SendMessageW(h, EM_SETSEL, -1, -1)
        user32.SendMessageW(h, EM_REPLACESEL, 0, ctypes.c_wchar_p(text))


def show_error(prefix, obj):
    msgbox('%s：%s' % (prefix, obj.get('error', '未知错误') if isinstance(obj, dict) else obj),
           TITLE, MB_OK | MB_ICONWARNING)


# ---------- 文件视图 ----------
def load_dir(rel=''):
    ok, obj, _ = api('GET', '/api/list?path=' + q(rel))
    if not ok or not obj.get('ok'):
        show_error('读取目录失败', obj)
        return
    STATE['cur'] = obj.get('path', '')
    STATE['file_mode'] = 'files'
    STATE['entries'] = list(obj.get('entries', []))
    rows = [(e.get('name', ''), '文件夹' if e.get('type') == 'dir' else '文件',
             '' if e.get('type') == 'dir' else e.get('size_h', ''),
             fmt_time(e.get('mtime')), e.get('path', '')) for e in STATE['entries']]
    fill_lv(user32.GetDlgItem(STATE['hwnd'], CID_LIST), rows)
    set_text(STATE['hwnd'], STATE['cur'], CID_ADDR)
    update_file_toolbar()
    log_status('共 %d 项 · 文件' % len(rows))


def load_deleted():
    ok, obj, _ = api('GET', '/api/deleted')
    if not ok or not obj.get('ok'):
        show_error('读取回收站失败', obj)
        return
    STATE['file_mode'] = 'recycle'
    STATE['entries'] = list(obj.get('entries', []))
    rows = [(e.get('name', ''), '文件夹' if e.get('type') == 'dir' else '文件',
             e.get('size_h', ''), e.get('deleted_at', ''), e.get('id', '')) for e in STATE['entries']]
    fill_lv(user32.GetDlgItem(STATE['hwnd'], CID_LIST), rows)
    set_text(STATE['hwnd'], '回收站（保留 %s 天，共 %s）'
             % (obj.get('retain_days', ''), obj.get('total_h', '')), CID_ADDR)
    update_file_toolbar()
    log_status('回收站共 %d 项' % len(rows))


def do_search():
    kw = input_box(STATE['hwnd'], '搜索文件', '输入文件名关键词：')
    if not kw:
        return
    ok, obj, _ = api('GET', '/api/search?q=' + q(kw) + '&limit=300')
    if not ok or not obj.get('ok'):
        show_error('搜索失败', obj)
        return
    STATE['file_mode'] = 'search'
    STATE['entries'] = list(obj.get('entries', []))
    rows = [(e.get('name', ''), '文件夹' if e.get('type') == 'dir' else '文件',
             '' if e.get('type') == 'dir' else e.get('size_h', ''),
             fmt_time(e.get('mtime')), e.get('path', '')) for e in STATE['entries']]
    fill_lv(user32.GetDlgItem(STATE['hwnd'], CID_LIST), rows)
    set_text(STATE['hwnd'], '搜索「%s」的结果' % kw, CID_ADDR)
    update_file_toolbar()
    log_status('搜索「%s」：%d 条结果' % (kw, len(rows)))


def update_file_toolbar():
    rec = STATE['file_mode'] == 'recycle'
    for cid, show in [(CID_RESTORE, rec), (CID_PURGE, rec),
                      (CID_UPLOAD, not rec), (CID_MKDIR, not rec),
                      (CID_DOWNLOAD, not rec), (CID_OPEN, not rec),
                      (CID_RENAME, not rec), (CID_DELETE, not rec),
                      (CID_SEARCH, not rec), (CID_RECYCLE, not rec),
                      (CID_UP, not rec), (CID_ALL, not rec),
                      (CID_ZIP, not rec)]:
        h = user32.GetDlgItem(STATE['hwnd'], cid)
        if h:
            user32.ShowWindow(h, SW_SHOW if show else SW_HIDE)


def selected_file():
    return lv_selected(user32.GetDlgItem(STATE['hwnd'], CID_LIST), STATE['entries'])


def do_upload():
    files = pick_files(STATE['hwnd'])
    if not files:
        return
    target = STATE['cur'] if STATE['file_mode'] == 'files' else ''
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
            show_error('上传失败：%s' % name, obj)
    if STATE['file_mode'] == 'files':
        load_dir(STATE['cur'])
    log_status('上传完成：成功 %d 个，失败 %d 个' % (done, fail))


def do_download(open_with=False):
    e = selected_file()
    if not e or e.get('type') == 'dir':
        msgbox('请先选中一个文件', TITLE, MB_OK | MB_ICONWARNING)
        return
    rel = e.get('path') or e.get('name')
    ok, obj, _ = api('POST', '/api/download',
                     data=json.dumps({'paths': [rel]}).encode('utf-8'),
                     ctype='application/json')
    if not ok or not obj.get('ok'):
        show_error('获取下载地址失败', obj)
        return
    url = obj.get('url', '')
    name = obj.get('name') or os.path.basename(rel)
    log_status('下载中：%s' % name)
    ok2, body, _ = api('GET', url, binary=True)
    if not ok2:
        show_error('下载失败', {'error': str(body)})
        return
    if open_with:
        preview = os.path.join(os.environ.get('TEMP', os.path.expanduser('~')), '手机互传预览')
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
    ok, obj, _ = post('/api/mkdir', path=STATE['cur'], name=name)
    if not ok or not obj.get('ok'):
        show_error('新建文件夹失败', obj)
        return
    load_dir(STATE['cur'])


def do_rename():
    e = selected_file()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    cur_name = e.get('name', '')
    new_name = input_box(STATE['hwnd'], '重命名', '输入新名称：', cur_name)
    if not new_name or new_name == cur_name:
        return
    p = e.get('path') or (STATE['cur'].rstrip('/\\') + '/' + cur_name)
    parent = p.rsplit('/', 1)[0] if '/' in p else ''
    ok, obj, _ = post('/api/rename', path=parent, to=new_name)
    if not ok or not obj.get('ok'):
        show_error('重命名失败', obj)
        return
    load_dir(STATE['cur'])


def do_delete():
    e = selected_file()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    name = e.get('name', '')
    ans = input_box(STATE['hwnd'], '删除确认',
                    '删除会移入回收站。请手打「删除」两个字确认：\n%s' % name)
    if ans != '删除':
        return
    rel = e.get('path') or name
    ok, obj, _ = post('/api/delete', path=rel, confirm='删除')
    if not ok or not obj.get('ok'):
        show_error('删除失败', obj)
        return
    load_dir(STATE['cur'])


def do_restore():
    e = selected_file()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    ok, obj, _ = post('/api/restore', id=e.get('id', ''))
    if not ok or not obj.get('ok'):
        show_error('还原失败', obj)
        return
    load_deleted()
    log_status('已还原：%s' % obj.get('restored', ''))


def do_purge():
    e = selected_file()
    if not e:
        msgbox('请先选中一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    ans = input_box(STATE['hwnd'], '彻底删除',
                    '彻底删除后无法恢复。请手打「删除」两个字确认：\n%s' % e.get('name', ''))
    if ans != '删除':
        return
    ok, obj, _ = post('/api/purge', id=e.get('id', ''), confirm='删除')
    if not ok or not obj.get('ok'):
        show_error('彻底删除失败', obj)
        return
    load_deleted()


def do_zip():
    """打包当前目录下选中的项目，或当前目录全部内容。"""
    e = selected_file()
    target = (e.get('path') or e.get('name')) if e else STATE['cur']
    if not target:
        msgbox('请先进入一个文件夹', TITLE, MB_OK | MB_ICONWARNING)
        return
    ok, obj, _ = api('GET', '/api/zip?path=' + q(target) + '&s=320')
    if not ok or not obj.get('ok'):
        show_error('打包失败', obj)
        return
    url = obj.get('url') or obj.get('download')
    if not url:
        msgbox('打包未返回下载地址', TITLE, MB_OK | MB_ICONWARNING)
        return
    ok2, body, hdrs = api('GET', url, binary=True)
    if not ok2:
        show_error('下载压缩包失败', {'error': str(body)})
        return
    cd = hdrs.get('Content-Disposition', '') if hdrs else ''
    name = '手机互传打包.zip'
    if 'filename=' in cd:
        name = cd.split('filename=', 1)[1].strip('"\'')
    folder = pick_dir(STATE['hwnd'], '选择压缩包保存位置')
    if not folder:
        return
    local = os.path.join(folder, os.path.basename(name))
    try:
        with open(local, 'wb') as f:
            f.write(body)
        log_status('打包已保存：%s' % local)
    except OSError as ex:
        msgbox('保存失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)


def do_file_double_click():
    e = selected_file()
    if not e:
        return
    if STATE['file_mode'] == 'recycle':
        return
    if e.get('type') == 'dir':
        load_dir(e.get('path') or e.get('name', ''))
    else:
        do_download(open_with=True)


# ---------- 分享视图 ----------
def load_share():
    ok, sh, _ = api('GET', '/api/share_info')
    ok2, st, _ = api('GET', '/api/settings')
    ok3, smb, _ = api('GET', '/api/smb_status')
    public = sh.get('public', '') if ok and sh.get('ok') else ''
    port = sh.get('port', '') if ok and sh.get('ok') else ''
    lan = 'http://127.0.0.1:%s' % port if port else STATE['base']
    lines = [
        '本机端口：%s' % (port or '未知'),
        '本机访问：%s' % lan,
        '公网地址：%s' % (public or '未开启（请运行「启动公网访问」）'),
        '管理员口令：%s' % ('已设置' if ok2 and st.get('has_token') else '未设置'),
        '访客口令：%s' % ('已设置' if ok2 and st.get('has_guest') else '未开启'),
        'SMB 共享：%s（账号 %s）' % ('已开启' if ok3 and smb.get('share') else '未开启',
                                  smb.get('account_name', '') if ok3 else ''),
        '',
        '提示：发给家人请使用公网地址加访客口令；地址以「启动公网访问」输出为准。',
    ]
    set_edit_text(CID_S_INFO, '\r\n'.join(lines))
    STATE['share_public'] = public
    STATE['share_lan'] = lan
    log_status('分享信息已刷新')


def share_copy_addr():
    target = STATE.get('share_public') or STATE.get('share_lan') or STATE['base']
    if copy_to_clipboard(target):
        log_status('已复制地址：%s' % target)
    else:
        msgbox('复制失败，请手动选择：\n%s' % target, TITLE, MB_OK | MB_ICONWARNING)


def share_save_qr():
    target = STATE.get('share_public') or STATE.get('share_lan') or STATE['base']
    ok, png, _ = api('GET', '/api/qr?text=' + q(target), binary=True)
    if not ok:
        show_error('生成二维码失败', {'error': '请检查 segno 依赖'})
        return
    path = pick_save_path(STATE['hwnd'], '手机互传-二维码.png')
    if not path:
        return
    try:
        with open(path, 'wb') as f:
            f.write(png)
        log_status('二维码已保存：%s' % path)
    except OSError as ex:
        msgbox('保存失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)


def share_generate_pwd():
    cur = input_box(STATE['hwnd'], '生成新口令', '请输入当前管理员口令确认：', '', password=True)
    if not cur:
        return
    new = input_box(STATE['hwnd'], '生成新口令', '输入新访客口令（留空则关闭访客访问）：')
    if new is None:
        return
    ok, obj, _ = post('/api/settings_set', field='访客口令', value=new, confirm=cur)
    if not ok or not obj.get('ok'):
        show_error('设置访客口令失败', obj)
        return
    log_status('访客口令已更新')
    load_share()


def share_copy_pwd():
    ok, obj, _ = api('GET', '/api/settings')
    if not ok or not obj.get('ok'):
        show_error('读取设置失败', obj)
        return
    msgbox('出于安全考虑，服务端不回传明文口令。\r\n'
           '本机口令可在「D:\\手机互传\\程序\\后台设置.txt」或桌面口令文件中查看。',
           TITLE, MB_OK | MB_ICONINFORMATION)


def share_smb_toggle():
    ok, st, _ = api('GET', '/api/smb_status')
    action = 'off' if ok and st.get('share') else 'on'
    ok2, obj, _ = post('/api/smb_set', action=action)
    if not ok2 or not obj.get('ok'):
        show_error('SMB 操作失败', obj)
        return
    log_status('SMB 共享已%s' % ('关闭' if action == 'off' else '开启'))
    load_share()


# ---------- 通知视图 ----------
def load_notice():
    ok, lg, _ = api('GET', '/api/notify_log')
    ok2, dr, _ = api('GET', '/api/del_req_list')
    STATE['notes'] = list(lg.get('items', [])) if ok and lg.get('ok') else []
    STATE['delreq'] = list(dr.get('pending', [])) + list(dr.get('recent', [])) if ok2 and dr.get('ok') else []
    rows = [(fmt_time(x.get('t')), x.get('lv', ''), x.get('title', ''), x.get('body', ''))
            for x in STATE['notes']]
    n1 = fill_lv(user32.GetDlgItem(STATE['hwnd'], CID_N_LIST), rows)
    rows2 = [(x.get('name', ''), x.get('type', ''), x.get('dev', ''),
              x.get('ip', ''), x.get('state', ''), fmt_time(x.get('time')))
             for x in STATE['delreq']]
    n2 = fill_lv(user32.GetDlgItem(STATE['hwnd'], CID_N_DELREQ), rows2)
    try:
        post('/api/badge_seen')
    except Exception:
        pass
    log_status('通知 %d 条 · 删除申请 %d 条' % (n1, n2))


def notice_delreq(action):
    e = lv_selected(user32.GetDlgItem(STATE['hwnd'], CID_N_DELREQ), STATE['delreq'])
    if not e or e.get('state') != 'pending':
        msgbox('请先选中一条待审批的删除申请', TITLE, MB_OK | MB_ICONWARNING)
        return
    ok, obj, _ = post('/api/del_req_set', id=e.get('id', ''), action=action)
    if not ok or not obj.get('ok'):
        show_error('审批失败', obj)
        return
    log_status('已%s删除申请' % ('允许' if action == 'approve' else '拒绝'))
    load_notice()


# ---------- 群聊视图 ----------
def load_chat():
    ok, ms, _ = api('GET', '/api/msgs')
    ok2, gr, _ = api('GET', '/api/group_list')
    STATE['chats'] = list(ms.get('msgs', [])) if ok and ms.get('ok') else []
    STATE['groups'] = list(gr.get('groups', [])) if ok2 and gr.get('ok') else []
    scopes = [('', '公开群聊'), ('me', '管理员私密')] + \
             [('g' + g.get('id', ''), '群：' + g.get('name', '')) for g in STATE['groups']]
    lb = user32.GetDlgItem(STATE['hwnd'], CID_C_SCOPE)
    glb = user32.GetDlgItem(STATE['hwnd'], CID_C_GROUPS)
    user32.SendMessageW(lb, LB_RESETCONTENT, 0, None)
    user32.SendMessageW(glb, LB_RESETCONTENT, 0, None)
    STATE['scope_names'] = []
    for i, (code, label) in enumerate(scopes):
        user32.SendMessageW(lb, LB_ADDSTRING, 0, ctypes.c_wchar_p(label))
        user32.SendMessageW(lb, LB_SETITEMDATA, i, i)
        STATE['scope_names'].append((code, label))
    for i, g in enumerate(STATE['groups']):
        user32.SendMessageW(glb, LB_ADDSTRING, 0, ctypes.c_wchar_p('%s（%d/%d 人）'
                            % (g.get('name', ''), g.get('count', 0), g.get('max', 50))))
        user32.SendMessageW(glb, LB_SETITEMDATA, i, i)
    render_chat_msgs()
    log_status('消息 %d 条 · 群组 %d 个' % (len(STATE['chats']), len(STATE['groups'])))


def render_chat_msgs():
    scope = STATE.get('scope', '')
    lines = []
    for m in STATE['chats']:
        ms = m.get('scope', '')
        if scope == 'me' and ms != 'me':
            continue
        if scope.startswith('g') and ms != scope:
            continue
        if not scope and ms in ('me',) or (not scope and ms.startswith('g')):
            continue
        text = m.get('text', '')
        att = m.get('file') or {}
        if att.get('name'):
            text += ('\r\n[附件] ' + str(att.get('name')))
        lines.append('[%s] %s：%s' % (fmt_time(m.get('t')), m.get('name', '未知'), text))
    set_edit_text(CID_C_MSG, '\r\n'.join(lines))


def chat_scope_changed():
    lb = user32.GetDlgItem(STATE['hwnd'], CID_C_SCOPE)
    idx = user32.SendMessageW(lb, LB_GETCURSEL, 0, None)
    if 0 <= idx < len(STATE['scope_names']):
        STATE['scope'] = STATE['scope_names'][idx][0]
    else:
        STATE['scope'] = ''
    render_chat_msgs()


def chat_send():
    text = get_text(STATE['hwnd'], CID_C_INPUT).strip()
    if not text:
        return
    ok, obj, _ = post('/api/msg_send', text=text, scope=STATE.get('scope', ''))
    if not ok or not obj.get('ok'):
        show_error('发送失败', obj)
        return
    set_text(STATE['hwnd'], '', CID_C_INPUT)
    load_chat()


def chat_group_action(action):
    if action == 'add':
        name = input_box(STATE['hwnd'], '新建群聊', '输入群名称：')
        if not name:
            return
        ok, obj, _ = post('/api/group_add', name=name)
    else:
        lb = user32.GetDlgItem(STATE['hwnd'], CID_C_GROUPS)
        idx = user32.SendMessageW(lb, LB_GETCURSEL, 0, None)
        if idx < 0 or idx >= len(STATE['groups']):
            msgbox('请先选中一个群', TITLE, MB_OK | MB_ICONWARNING)
            return
        gid = STATE['groups'][idx].get('id', '')
        if action == 'rename':
            name = input_box(STATE['hwnd'], '重命名群聊', '输入新群名称：',
                             STATE['groups'][idx].get('name', ''))
            if not name:
                return
            ok, obj, _ = post('/api/group_rename', id=gid, name=name)
        elif action == 'del':
            ans = input_box(STATE['hwnd'], '解散群聊', '请手打「删除」确认解散该群：')
            if ans != '删除':
                return
            ok, obj, _ = post('/api/group_del', id=gid)
        elif action == 'member':
            devid = input_box(STATE['hwnd'], '群成员管理', '输入设备编号（可在「设备」视图查看）：')
            if not devid:
                return
            ok, obj, _ = post('/api/group_member', id=gid, dev=devid, action='add')
        else:
            return
    if not ok or not obj.get('ok'):
        show_error('群操作失败', obj)
        return
    load_chat()


def chat_clear():
    ans = input_box(STATE['hwnd'], '清空消息', '请手打「删除」确认清空全部消息：')
    if ans != '删除':
        return
    ok, obj, _ = post('/api/msg_delete', mode='all', confirm='删除')
    if not ok or not obj.get('ok'):
        show_error('清空消息失败', obj)
        return
    load_chat()


# ---------- 设备视图 ----------
def load_devices():
    ok, dl, _ = api('GET', '/api/dev_list')
    ok2, bl, _ = api('GET', '/api/ban_list')
    STATE['devs'] = list(dl.get('devs', [])) if ok and dl.get('ok') else []
    bans = list(bl.get('bans', [])) if ok2 and bl.get('ok') else []
    rows = [(x.get('note') or x.get('name', ''), x.get('name', ''),
             x.get('ip', ''), x.get('state', ''),
             '固定' if x.get('pinned') else '', fmt_time(x.get('last')), x.get('id', ''))
            for x in STATE['devs']]
    fill_lv(user32.GetDlgItem(STATE['hwnd'], CID_D_LIST), rows)
    brows = []
    if isinstance(bans, dict):
        brows = [(ip, str(v)) for ip, v in bans.items()]
    elif isinstance(bans, list):
        brows = [(str(x.get('ip', '')), str(x.get('until', x.get('remain', '')))) for x in bans]
    STATE['bans'] = brows
    fill_lv(user32.GetDlgItem(STATE['hwnd'], CID_D_BANS), brows)
    log_status('设备 %d 台 · 封禁 %d 条 · 严格模式%s'
               % (len(STATE['devs']), len(brows), '开' if dl.get('strict') else '关'))


def device_action(action):
    e = lv_selected(user32.GetDlgItem(STATE['hwnd'], CID_D_LIST), STATE['devs'])
    if not e:
        msgbox('请先选中一台设备', TITLE, MB_OK | MB_ICONWARNING)
        return
    devid = e.get('id', '')
    if action == 'note':
        note = input_box(STATE['hwnd'], '设备备注', '输入备注（最多 24 字）：', e.get('note', ''))
        if note is None:
            return
        ok, obj, _ = post('/api/dev_set', id=devid, action='note', note=note)
    elif action == 'pin':
        ok, obj, _ = post('/api/dev_pin', id=devid, action='unpin' if e.get('pinned') else 'pin')
    elif action in ('approve', 'deny', 'remove'):
        ok, obj, _ = post('/api/dev_set', id=devid, action=action)
    else:
        return
    if not ok or not obj.get('ok'):
        show_error('设备操作失败', obj)
        return
    if action == 'pin' and obj.get('code'):
        msgbox('该设备的固定识别码：\n%s' % obj['code'], TITLE, MB_OK | MB_ICONINFORMATION)
    load_devices()


def device_strict():
    ok, obj, _ = api('GET', '/api/dev_strict')
    if not ok or not obj.get('ok'):
        show_error('读取严格模式失败', obj)
        return
    msgbox('当前设备严格模式：%s' % ('开启' if obj.get('strict') else '关闭'),
           TITLE, MB_OK | MB_ICONINFORMATION)


def ban_action(action):
    if action == 'unban':
        e = lv_selected(user32.GetDlgItem(STATE['hwnd'], CID_D_BANS), STATE.get('bans', []))
        if not e:
            msgbox('请先选中一条封禁记录', TITLE, MB_OK | MB_ICONWARNING)
            return
        ip = e[0]
    else:
        ip = input_box(STATE['hwnd'], '封禁 IP', '输入要封禁的 IP 地址：')
        if not ip:
            return
    ok, obj, _ = post('/api/ban_set', action=action, ip=ip, seconds=3600)
    if not ok or not obj.get('ok'):
        show_error('封禁操作失败', obj)
        return
    load_devices()


# ---------- 版本更新视图 ----------
def load_about():
    ok, usage, _ = api('GET', '/api/usage')
    ok2, st, _ = api('GET', '/api/settings')
    lines = [
        '手机互传 · 桌面版 v%s（纯 Win32 原生窗口）' % VER,
        '说明：桌面端、网页端、手机端共用本机 8080 服务与同一份数据。',
        '',
        '服务端设置：连续输错上限 %s 次，封禁 %s 秒'
        % (st.get('maxfails', '?') if ok2 and st.get('ok') else '?',
           st.get('locksec', '?') if ok2 and st.get('ok') else '?'),
        '',
        '共享目录占用：',
    ]
    if ok and usage.get('ok'):
        for it in usage.get('items', []):
            lines.append('  %s  %s' % (it.get('name', ''), it.get('size_h', '')))
        lines.append('合计：%s' % usage.get('total_h', ''))
    set_edit_text(CID_A_INFO, '\r\n'.join(lines))
    log_status('版本与占用信息已刷新')


def about_home():
    try:
        os.startfile('https://github.com/CNADreams/wenjian-huchuan')
    except OSError as ex:
        msgbox('打开项目页失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)


# ---------- 后台设置视图 ----------
def load_admin():
    ok, st, _ = api('GET', '/api/settings')
    ok2, sh, _ = api('GET', '/api/share_info')
    ok3, dl, _ = api('GET', '/api/dev_list')
    lines = [
        '管理员口令：%s' % ('已设置' if ok and st.get('has_token') else '未设置'),
        '访客口令：%s' % ('已设置' if ok and st.get('has_guest') else '未开启'),
        '安全策略：连续输错 %s 次后封禁 %s 秒'
        % (st.get('maxfails', '?') if ok else '?', st.get('locksec', '?') if ok else '?'),
        '设备严格模式：%s' % ('开启' if ok3 and dl.get('strict') else '关闭'),
        '本机端口：%s' % (sh.get('port', '?') if ok2 else '?'),
        '公网地址：%s' % (sh.get('public') or '未开启'),
        '',
        '更多管理操作（封禁名单、群成员、设备审批）可在对应视图中完成。',
    ]
    set_edit_text(CID_M_INFO, '\r\n'.join(lines))
    log_status('后台设置已刷新')


def admin_change_pw(field):
    cur = input_box(STATE['hwnd'], '修改口令', '请输入当前管理员口令确认：', '', password=True)
    if not cur:
        return
    new = input_box(STATE['hwnd'], '修改口令', '请输入新%s（至少 8 位）：' % field, '', password=True)
    if not new:
        return
    ok, obj, _ = post('/api/settings_set', field=field, value=new, confirm=cur)
    if not ok or not obj.get('ok'):
        show_error('修改失败', obj)
        return
    log_status('%s已更新，重新输入口令后生效' % field)
    load_admin()


def admin_bancfg():
    mf = input_box(STATE['hwnd'], '安全策略', '连续输错次数上限（如 5）：', '5')
    if not mf:
        return
    ls = input_box(STATE['hwnd'], '安全策略', '封禁秒数（如 1000）：', '1000')
    if not ls:
        return
    ok, obj, _ = post('/api/settings_set', field='封禁', value='%s %s' % (mf, ls))
    if not ok or not obj.get('ok'):
        show_error('设置失败', obj)
        return
    load_admin()


def admin_lock():
    cur = input_box(STATE['hwnd'], '锁定私人空间', '请输入当前管理员口令：', '', password=True)
    if not cur:
        return
    ok, obj, _ = api('GET', '/api/lock?strict=' + q(cur))
    if not ok or not obj.get('ok'):
        show_error('锁定失败', obj)
        return
    load_admin()


def admin_unlock():
    cur = input_box(STATE['hwnd'], '解锁私人空间', '请输入管理员口令：', '', password=True)
    if not cur:
        return
    ok, obj, _ = api('GET', '/api/unlock?pw=' + q(cur))
    if not ok or not obj.get('ok'):
        show_error('解锁失败', obj)
        return
    load_admin()


def admin_clear_cache():
    folder = os.path.join(CFG_DIR, 'thumbcache')
    files = 0
    try:
        if os.path.isdir(folder):
            for f in os.listdir(folder):
                p = os.path.join(folder, f)
                if os.path.isfile(p):
                    os.remove(p)
                    files += 1
    except OSError as ex:
        msgbox('清理失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
        return
    log_status('已清理缩略图缓存 %d 个文件' % files)


def admin_diag():
    script = os.path.join(os.environ.get('APPDATA', ''), APP, '一键检测修复.cmd')
    if not os.path.isfile(script):
        script = os.path.join(os.path.dirname(sys.executable), '一键检测修复.cmd')
    if os.path.isfile(script):
        try:
            os.startfile(script)
            log_status('已启动一键检测修复')
        except OSError as ex:
            msgbox('启动失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
    else:
        msgbox('未找到本机一键检测修复脚本', TITLE, MB_OK | MB_ICONWARNING)


# ---------- 控件注册与布局 ----------
def reg(view, hwnd):
    STATE['reg'].setdefault(view, []).append(hwnd)
    return hwnd


def btn(parent, text, cid, view):
    h = make_ctrl('Button', text, BS_PUSHBUTTON | WS_TABSTOP, 0, 0, 80, 32, parent, cid)
    if FONT:
        user32.SendMessageW(h, WM_SETFONT, FONT, 1)
    return reg(view, h)


def edit(parent, text, cid, view, style=0):
    h = make_ctrl('Edit', text, WS_BORDER | WS_TABSTOP | style, 0, 0, 200, 28, parent, cid)
    if FONT:
        user32.SendMessageW(h, WM_SETFONT, FONT, 1)
    return reg(view, h)


def label(parent, text, view, cid=0):
    h = make_ctrl('Static', text, SS_LEFT, 0, 0, 200, 24, parent, cid)
    if FONT:
        user32.SendMessageW(h, WM_SETFONT, FONT, 1)
    return reg(view, h)


def button_width(text, pad=26, min_w=72):
    return max(min_w, sum(15 if ord(ch) > 127 else 8 for ch in text) + pad)


def create_views(hwnd):
    # 顶部导航
    STATE['nav'] = []
    for text, cid in NAV:
        h = btn(hwnd, text, cid, 'nav')
        STATE['nav'].append((cid, h, text))

    # 文件视图
    files_btns = [
        ('上传', CID_UPLOAD), ('新建文件夹', CID_MKDIR), ('下载', CID_DOWNLOAD),
        ('用系统程序打开', CID_OPEN), ('重命名', CID_RENAME), ('删除', CID_DELETE),
        ('搜索', CID_SEARCH), ('回收站', CID_RECYCLE), ('上级', CID_UP),
        ('全选', CID_ALL), ('打包下载', CID_ZIP), ('还原', CID_RESTORE),
        ('彻底删除', CID_PURGE), ('刷新', CID_REFRESH),
    ]
    for text, cid in files_btns:
        btn(hwnd, text, cid, 'files')
    edit(hwnd, '', CID_ADDR, 'files', ES_AUTOHSCROLL)
    STATE['list'] = reg('files', make_lv(hwnd, CID_LIST, [
        ('名称', 360), ('类型', 90), ('大小', 120), ('修改时间', 180), ('路径', 320)]))

    # 分享视图
    for text, cid in [('复制公网地址', CID_S_COPY), ('保存二维码', CID_S_QR),
                      ('设置访客口令', CID_S_GENPWD), ('复制本机地址', CID_S_COPYPWD),
                      ('打开网页版', CID_S_WEB), ('SMB 共享开关', CID_S_SMB),
                      ('刷新', CID_S_REFRESH)]:
        btn(hwnd, text, cid, 'share')
    edit(hwnd, '', CID_S_INFO, 'share', ES_MULTILINE | ES_READONLY | WS_VSCROLL)

    # 通知视图
    for text, cid in [('允许删除', CID_N_APPROVE), ('拒绝删除', CID_N_REJECT),
                      ('标记已看', CID_N_SEEN), ('刷新', CID_N_REFRESH),
                      ('清空通知', CID_N_CLEAR)]:
        btn(hwnd, text, cid, 'notice')
    label(hwnd, '系统通知', 'notice')
    STATE['notice_lv'] = reg('notice', make_lv(hwnd, CID_N_LIST, [
        ('时间', 150), ('级别', 70), ('标题', 220), ('内容', 500)]))
    label(hwnd, '访客删除申请', 'notice')
    STATE['delreq_lv'] = reg('notice', make_lv(hwnd, CID_N_DELREQ, [
        ('名称', 220), ('类型', 70), ('设备', 220), ('IP', 160), ('状态', 100), ('时间', 150)]))

    # 群聊视图
    for text, cid in [('发送消息', CID_C_SEND), ('刷新', CID_C_REFRESH),
                      ('新建群', CID_C_GRPADD), ('重命名群', CID_C_GRPRENAME),
                      ('解散群', CID_C_GRPDEL), ('加群成员', CID_C_MEMADD),
                      ('清空消息', CID_C_CLEAR)]:
        btn(hwnd, text, cid, 'chat')
    label(hwnd, '消息范围', 'chat')
    reg('chat', make_ctrl('ListBox', '', LBS_NOTIFY | WS_BORDER | WS_VSCROLL | WS_TABSTOP,
                          0, 0, 180, 100, hwnd, CID_C_SCOPE))
    reg('chat', make_ctrl('ListBox', '', LBS_NOTIFY | WS_BORDER | WS_VSCROLL | WS_TABSTOP,
                          0, 0, 180, 100, hwnd, CID_C_GROUPS))
    edit(hwnd, '', CID_C_MSG, 'chat', ES_MULTILINE | ES_READONLY | WS_VSCROLL)
    edit(hwnd, '', CID_C_INPUT, 'chat', ES_MULTILINE | ES_WANTRETURN | WS_VSCROLL)

    # 设备视图
    for text, cid in [('允许设备', CID_D_APPROVE), ('拒绝设备', CID_D_DENY),
                      ('设备备注', CID_D_NOTE), ('固定/取消固定', CID_D_PIN),
                      ('严格模式', CID_D_STRICT), ('解封 IP', CID_D_UNBAN),
                      ('封禁 IP', CID_D_BAN), ('刷新', CID_D_REFRESH)]:
        btn(hwnd, text, cid, 'devices')
    label(hwnd, '已连接设备', 'devices')
    STATE['dev_lv'] = reg('devices', make_lv(hwnd, CID_D_LIST, [
        ('备注', 160), ('设备', 200), ('IP', 180), ('状态', 100),
        ('固定', 70), ('最近在线', 150), ('设备编号', 320)]))
    label(hwnd, '封禁名单', 'devices')
    STATE['ban_lv'] = reg('devices', make_lv(hwnd, CID_D_BANS, [('IP', 300), ('到期/剩余', 200)]))

    # 版本更新视图
    for text, cid in [('刷新', CID_A_USAGE), ('打开项目主页', CID_A_HOME),
                      ('检查更新', CID_A_CHECK)]:
        btn(hwnd, text, cid, 'about')
    edit(hwnd, '', CID_A_INFO, 'about', ES_MULTILINE | ES_READONLY | WS_VSCROLL)

    # 后台设置视图
    for text, cid in [('修改管理员口令', CID_M_PW), ('修改访客口令', CID_M_GUEST),
                      ('安全策略', CID_M_BANCFG), ('锁定私人空间', CID_M_LOCK),
                      ('解锁私人空间', CID_M_UNLOCK), ('清理缓存', CID_M_CACHE),
                      ('一键检测修复', CID_M_DIAG), ('刷新', CID_M_REFRESH)]:
        btn(hwnd, text, cid, 'admin')
    edit(hwnd, '', CID_M_INFO, 'admin', ES_MULTILINE | ES_READONLY | WS_VSCROLL)

    # 公共状态栏
    st = make_ctrl('Static', '准备就绪', SS_LEFT, 10, 600, 1200, 24, hwnd, CID_STATUS)
    if FONT:
        user32.SendMessageW(st, WM_SETFONT, FONT, 1)
    STATE['status_hwnd'] = st


def relayout(hwnd):
    r = RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(r)):
        return
    cw, ch = r.right - r.left, r.bottom - r.top
    if cw < 400 or ch < 260:
        return
    # 导航栏
    x, y = 10, 10
    for cid, h, text in STATE['nav']:
        bw = button_width(text, 30, 90)
        if x + bw > cw - 10:
            break
        user32.MoveWindow(h, x, y, bw, 34, True)
        x += bw + 6
    nav_bottom = 52

    view = STATE['view']
    # 工具栏：仅排列当前视图可见按钮
    x, y = 10, nav_bottom
    toolbar_h = 40
    for h in STATE['reg'].get(view, []):
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(h, cls, 64)
        if cls.value != 'Button' or not user32.IsWindowVisible(h):
            continue
        txt = get_text(h)
        bw = button_width(txt, 24, 72)
        if x + bw > cw - 10 and x > 10:
            x = 10
            y += 38
            toolbar_h += 38
        user32.MoveWindow(h, x, y, bw, 32, True)
        x += bw + 6
    top = nav_bottom + toolbar_h + 2
    bottom = ch - 34
    height = max(80, bottom - top)
    width = max(200, cw - 20)
    inner = max(200, cw - 20)
    for h in STATE['reg'].get(view, []):
        cls = ctypes.create_unicode_buffer(64)
        user32.GetClassNameW(h, cls, 64)
        cid = user32.GetDlgCtrlID(h)
        if cls.value == 'Button':
            continue
        if view == 'files':
            if cid == CID_ADDR:
                user32.MoveWindow(h, 10, top, inner, 28, True)
            elif cid == CID_LIST:
                user32.MoveWindow(h, 10, top + 36, inner, max(80, height - 36), True)
        elif view == 'share':
            if cid == CID_S_INFO:
                user32.MoveWindow(h, 10, top, inner, height, True)
        elif view == 'notice':
            if cls.value == 'Static':
                # 两个 Static 按顺序分别是「系统通知」「访客删除申请」
                all_st = [x for x in STATE['reg']['notice'] if get_class(x) == 'Static']
                pos = all_st.index(h) if h in all_st else 0
                half = max(80, (height - 44) // 2)
                user32.MoveWindow(h, 10, top + pos * (half + 24), inner, 22, True)
            elif cid == CID_N_LIST:
                half = max(80, (height - 44) // 2)
                user32.MoveWindow(h, 10, top + 24, inner, half, True)
            elif cid == CID_N_DELREQ:
                half = max(80, (height - 44) // 2)
                user32.MoveWindow(h, 10, top + 24 + half + 24, inner, half, True)
        elif view == 'chat':
            left_w = 180
            right_w = 180
            mid_w = max(180, inner - left_w - right_w - 16)
            if cls.value == 'Static':
                all_st = [x for x in STATE['reg']['chat'] if get_class(x) == 'Static']
                pos = all_st.index(h) if h in all_st else 0
                user32.MoveWindow(h, 10 + pos * (left_w + 8 + mid_w + 8), top,
                                  left_w if pos == 0 else right_w, 22, True)
            elif cid == CID_C_SCOPE:
                user32.MoveWindow(h, 10, top + 24, left_w, max(80, height - 110), True)
            elif cid == CID_C_MSG:
                user32.MoveWindow(h, 10 + left_w + 8, top + 24, mid_w, max(80, height - 110), True)
            elif cid == CID_C_GROUPS:
                user32.MoveWindow(h, 10 + left_w + 8 + mid_w + 8, top + 24,
                                  right_w, max(80, height - 110), True)
            elif cid == CID_C_INPUT:
                user32.MoveWindow(h, 10, top + 24 + max(80, height - 110) + 6,
                                  inner, 72, True)
        elif view == 'devices':
            if cls.value == 'Static':
                all_st = [x for x in STATE['reg']['devices'] if get_class(x) == 'Static']
                pos = all_st.index(h) if h in all_st else 0
                half = max(80, (height - 44) // 2)
                user32.MoveWindow(h, 10, top + pos * (half + 24), inner, 22, True)
            elif cid == CID_D_LIST:
                half = max(80, (height - 44) // 2)
                user32.MoveWindow(h, 10, top + 24, inner, half, True)
            elif cid == CID_D_BANS:
                half = max(80, (height - 44) // 2)
                user32.MoveWindow(h, 10, top + 24 + half + 24, inner, half, True)
        elif view in ('about', 'admin'):
            cid_edit = CID_A_INFO if view == 'about' else CID_M_INFO
            if cid == cid_edit:
                user32.MoveWindow(h, 10, top, inner, height, True)
    user32.MoveWindow(STATE['status_hwnd'], 10, ch - 30, inner, 24, True)


def get_class(hwnd):
    buf = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(hwnd, buf, 64)
    return buf.value


def switch_view(view, load=True):
    STATE['view'] = view
    STATE['active'] = view
    for name, hs in STATE['reg'].items():
        if name == 'nav':
            continue
        for h in hs:
            user32.ShowWindow(h, SW_SHOW if name == view else SW_HIDE)
    for cid, h, text in STATE['nav']:
        set_text(h, '【%s】' % text if view == {'文件': 'files', '分享': 'share', '通知': 'notice',
                                        '群聊': 'chat', '设备': 'devices', '版本更新': 'about',
                                        '后台设置': 'admin'}[text] else text)
    if view == 'files':
        update_file_toolbar()
    relayout(STATE['hwnd'])
    if not load:
        return
    loader = {'files': lambda: load_dir(STATE['cur']),
              'share': load_share, 'notice': load_notice, 'chat': load_chat,
              'devices': load_devices, 'about': load_about, 'admin': load_admin}.get(view)
    if loader:
        try:
            loader()
        except Exception as ex:
            log_status('加载失败：%s' % ex)
    relayout(STATE['hwnd'])


# ---------- 主窗口过程 ----------
@WNDPROC
def main_proc(hwnd, message, wparam, lparam):
    if message == WM_CREATE:
        STATE['hwnd'] = hwnd
        create_views(hwnd)
        switch_view('files', load=False)
        return 0

    if message == WM_SIZE:
        if wparam != 1:
            relayout(hwnd)
        return 0

    if message == WM_ERASEBKGND:
        r = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(r))
        user32.FillRect(wparam, ctypes.byref(r), BG_BRUSH)
        return 1

    if message == WM_PAINT:
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, ctypes.byref(ps))
        user32.FillRect(hdc, ctypes.byref(ps.rcPaint), BG_BRUSH)
        user32.EndPaint(hwnd, ctypes.byref(ps))
        return 0

    if message == WM_COMMAND:
        cid = wparam & 0xFFFF
        code = (wparam >> 16) & 0xFFFF
        if cid in VIEW_OF_NAV:
            switch_view(VIEW_OF_NAV[cid])
            return 0
        handlers = {
            CID_UPLOAD: do_upload, CID_MKDIR: do_mkdir,
            CID_DOWNLOAD: lambda: do_download(False), CID_OPEN: lambda: do_download(True),
            CID_RENAME: do_rename, CID_DELETE: do_delete,
            CID_SEARCH: do_search, CID_RECYCLE: load_deleted,
            CID_UP: lambda: load_dir(STATE['cur'].rsplit('/', 1)[0] if '/' in STATE['cur'] else ''),
            CID_RESTORE: do_restore, CID_PURGE: do_purge, CID_ZIP: do_zip,
            CID_REFRESH: lambda: load_deleted() if STATE['file_mode'] == 'recycle' else load_dir(STATE['cur']),
            CID_ALL: lambda: log_status('请按住 Shift 多选，或点击「打包下载」处理当前目录'),
            CID_S_COPY: share_copy_addr, CID_S_QR: share_save_qr,
            CID_S_GENPWD: share_generate_pwd, CID_S_COPYPWD: share_copy_pwd,
            CID_S_WEB: lambda: os.startfile(STATE['base'] + '/'),
            CID_S_SMB: share_smb_toggle, CID_S_REFRESH: load_share,
            CID_N_APPROVE: lambda: notice_delreq('approve'),
            CID_N_REJECT: lambda: notice_delreq('reject'),
            CID_N_SEEN: load_notice, CID_N_REFRESH: load_notice,
            CID_N_CLEAR: lambda: log_status('通知记录由服务端自动保留，无需手动清空'),
            CID_C_SEND: chat_send, CID_C_REFRESH: load_chat,
            CID_C_GRPADD: lambda: chat_group_action('add'),
            CID_C_GRPRENAME: lambda: chat_group_action('rename'),
            CID_C_GRPDEL: lambda: chat_group_action('del'),
            CID_C_MEMADD: lambda: chat_group_action('member'),
            CID_C_CLEAR: chat_clear,
            CID_D_APPROVE: lambda: device_action('approve'),
            CID_D_DENY: lambda: device_action('remove'),
            CID_D_NOTE: lambda: device_action('note'),
            CID_D_PIN: lambda: device_action('pin'),
            CID_D_STRICT: device_strict,
            CID_D_UNBAN: lambda: ban_action('unban'),
            CID_D_BAN: lambda: ban_action('ban'),
            CID_D_REFRESH: load_devices,
            CID_A_USAGE: load_about, CID_A_HOME: about_home, CID_A_CHECK: load_about,
            CID_M_PW: lambda: admin_change_pw('口令码'),
            CID_M_GUEST: lambda: admin_change_pw('访客口令'),
            CID_M_BANCFG: admin_bancfg, CID_M_LOCK: admin_lock,
            CID_M_UNLOCK: admin_unlock, CID_M_CACHE: admin_clear_cache,
            CID_M_DIAG: admin_diag, CID_M_REFRESH: load_admin,
        }
        if cid == CID_C_SCOPE and code == 1:
            chat_scope_changed()
            return 0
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
        try:
            hdr = ctypes.cast(lparam, ctypes.POINTER(NMHDR)).contents
        except Exception:
            return 0
        if hdr.idFrom == CID_LIST and hdr.code == NM_DBLCLK:
            do_file_double_click()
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


def main():
    STATE['devid'] = load_devid()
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

    w, h = 1280, 800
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
