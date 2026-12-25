#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Windows 原生界面（ctypes，零第三方依赖，不走 WebView2，不会假死）

重点：64 位下必须给每个 API 声明 argtypes/restype，
否则 HDC/HFONT/HWND 等 64 位句柄会被 ctypes 当成 32 位 int 截断，
表现为文字带白块、字体变黑块等渲染错乱。
"""

import ctypes
import os
from ctypes import wintypes

user32 = ctypes.windll.user32
shell32 = ctypes.windll.shell32
ole32 = ctypes.windll.ole32
gdi32 = ctypes.windll.gdi32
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

# ---------- 完整函数签名（关键：防止 64 位句柄被截断）----------
APIS = [
    (user32.CreateWindowExW, [DWORD, wintypes.LPCWSTR, wintypes.LPCWSTR, DWORD,
                              INT, INT, INT, INT, HWND, PVOID, PVOID, PVOID], HWND),
    (user32.RegisterClassExW, [PVOID], wintypes.ATOM),
    (user32.DefWindowProcW, [HWND, UINT, WPARAM, LPARAM], LRESULT),
    (user32.SendMessageW, [HWND, UINT, WPARAM, LPARAM], LRESULT),
    (user32.SetWindowTextW, [HWND, wintypes.LPCWSTR], BOOL),
    (user32.GetWindowTextW, [HWND, wintypes.LPWSTR, INT], INT),
    (gdi32.SetBkMode, [PVOID, INT], INT),
    (gdi32.SetTextColor, [PVOID, DWORD], DWORD),
    (user32.GetSysColorBrush, [INT], PVOID),
    (user32.LoadCursorW, [PVOID, PVOID], PVOID),
    (user32.ShowWindow, [HWND, INT], BOOL),
    (user32.UpdateWindow, [HWND], BOOL),
    (user32.DestroyWindow, [HWND], BOOL),
    (user32.PostQuitMessage, [INT], None),
    (user32.GetMessageW, [PVOID, HWND, UINT, UINT], BOOL),
    (user32.TranslateMessage, [PVOID], BOOL),
    (user32.DispatchMessageW, [PVOID], LRESULT),
    (user32.MessageBoxW, [HWND, wintypes.LPCWSTR, wintypes.LPCWSTR, UINT], INT),
    (user32.GetSystemMetrics, [INT], INT),
    (user32.FindWindowW, [wintypes.LPCWSTR, wintypes.LPCWSTR], HWND),
    (user32.PostMessageW, [HWND, UINT, WPARAM, LPARAM], BOOL),
    (user32.SetForegroundWindow, [HWND], BOOL),
    (user32.GetWindowRect, [HWND, PVOID], BOOL),
    (user32.GetClassNameW, [HWND, wintypes.LPWSTR, INT], INT),
    (user32.EnumChildWindows, [HWND, PVOID, LPARAM], BOOL),
    (user32.IsWindowVisible, [HWND], BOOL),
    (kernel32.GetModuleHandleW, [wintypes.LPCWSTR], PVOID),
    (gdi32.GetStockObject, [INT], PVOID),
    (gdi32.CreateFontIndirectW, [PVOID], PVOID),
    (user32.SystemParametersInfoW, [UINT, UINT, PVOID, UINT], BOOL),
    (shell32.SHBrowseForFolderW, [PVOID], PVOID),
    (shell32.SHGetPathFromIDListW, [PVOID, wintypes.LPWSTR], BOOL),
    (ole32.CoTaskMemFree, [PVOID], None),
]
for _fn, _args, _ret in APIS:
    _fn.argtypes = _args
    _fn.restype = _ret

# ---------- 文件夹选择框 ----------
class BROWSEINFOW(ctypes.Structure):
    _fields_ = [
        ('hwndOwner', HWND),
        ('pidlRoot', PVOID),
        ('pszDisplayName', wintypes.LPWSTR),
        ('lpszTitle', wintypes.LPCWSTR),
        ('ulFlags', wintypes.UINT),
        ('lpfn', PVOID),
        ('lParam', wintypes.LPARAM),
        ('iImage', ctypes.c_int),
    ]


BIF_RETURNONLYFSDIRS = 0x00000001
BIF_NEWDIALOGSTYLE = 0x00000040
BIF_EDITBOX = 0x00000010


def _browse_for_folder(title='选择文件夹', initial='', owner=None):
    buf = ctypes.create_unicode_buffer(260)
    bi = BROWSEINFOW()
    bi.hwndOwner = owner
    bi.pidlRoot = None
    # 关键修复：c_wchar_Array 必须 cast 成指针
    bi.pszDisplayName = ctypes.cast(buf, wintypes.LPWSTR)
    bi.lpszTitle = title
    bi.ulFlags = BIF_RETURNONLYFSDIRS | BIF_NEWDIALOGSTYLE | BIF_EDITBOX
    bi.lpfn = None
    bi.lParam = 0
    bi.iImage = 0
    pidl = shell32.SHBrowseForFolderW(ctypes.byref(bi))
    if not pidl:
        return ''
    path_buf = ctypes.create_unicode_buffer(1024)
    ok = shell32.SHGetPathFromIDListW(pidl, path_buf)
    ole32.CoTaskMemFree(pidl)
    return path_buf.value if ok else ''


def select_dir(title='选择安装目录', initial='', owner=None):
    return _browse_for_folder(title, initial, owner)


# ---------- 消息框 / 确认框 ----------
MB_OK = 0x00000000
MB_YESNO = 0x00000004
MB_ICONINFORMATION = 0x00000040
MB_ICONWARNING = 0x00000030
MB_ICONERROR = 0x00000010
IDYES = 6


def message(text, title='手机互传', flags=MB_OK | MB_ICONINFORMATION, owner=None):
    return user32.MessageBoxW(owner, text, title, flags)


def confirm(text, title='手机互传'):
    return user32.MessageBoxW(None, text, title, MB_YESNO | MB_ICONINFORMATION) == IDYES


def error(text, title='手机互传'):
    return user32.MessageBoxW(None, text, title, MB_OK | MB_ICONERROR)


# ---------- 原生安装窗口 ----------
CS_HREDRAW = 0x0002
CS_VREDRAW = 0x0001
WS_OVERLAPPED = 0x00000000
WS_CAPTION = 0x00C00000
WS_SYSMENU = 0x00080000
WS_MINIMIZEBOX = 0x00020000
WS_VISIBLE = 0x10000000
WS_CHILD = 0x40000000
WS_TABSTOP = 0x00010000
WS_BORDER = 0x00800000
ES_AUTOHSCROLL = 0x00000080
BS_DEFPUSHBUTTON = 0x00000001
BS_AUTOCHECKBOX = 0x00000003
WS_EX_DLGMODALFRAME = 0x00000001
WS_EX_WINDOWEDGE = 0x00000100

WM_CREATE = 0x0001
WM_DESTROY = 0x0002
WM_CLOSE = 0x0010
WM_COMMAND = 0x0111
WM_SETFONT = 0x0030
WM_CTLCOLORSTATIC = 0x0138
WM_CTLCOLORBTN = 0x0135
BM_GETCHECK = 0x00F0
BM_SETCHECK = 0x00F1
BST_CHECKED = 1
DEFAULT_GUI_FONT = 17
COLOR_BTNFACE = 15
TRANSPARENT = 1
SPI_GETNONCLIENTMETRICS = 0x0029
SW_SHOW = 5

ID_EDIT = 1001
ID_BROWSE = 1002
ID_AUTO = 1003
ID_INSTALL = 1004
ID_CANCEL = 1005

WNDPROC = ctypes.WINFUNCTYPE(LRESULT, HWND, UINT, WPARAM, LPARAM)


class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ('cbSize', wintypes.UINT),
        ('style', wintypes.UINT),
        ('lpfnWndProc', WNDPROC),
        ('cbClsExtra', ctypes.c_int),
        ('cbWndExtra', ctypes.c_int),
        ('hInstance', wintypes.HINSTANCE),
        ('hIcon', PVOID),
        ('hCursor', PVOID),
        ('hbrBackground', PVOID),
        ('lpszMenuName', wintypes.LPCWSTR),
        ('lpszClassName', wintypes.LPCWSTR),
        ('hIconSm', PVOID),
    ]


class MSG(ctypes.Structure):
    _fields_ = [
        ('hwnd', HWND),
        ('message', wintypes.UINT),
        ('wParam', wintypes.WPARAM),
        ('lParam', wintypes.LPARAM),
        ('time', wintypes.DWORD),
        ('pt', wintypes.POINT),
        ('lPrivate', wintypes.DWORD),
    ]


class LOGFONTW(ctypes.Structure):
    _fields_ = [
        ('lfHeight', wintypes.LONG),
        ('lfWidth', wintypes.LONG),
        ('lfEscapement', wintypes.LONG),
        ('lfOrientation', wintypes.LONG),
        ('lfWeight', wintypes.LONG),
        ('lfItalic', wintypes.BYTE),
        ('lfUnderline', wintypes.BYTE),
        ('lfStrikeOut', wintypes.BYTE),
        ('lfCharSet', wintypes.BYTE),
        ('lfOutPrecision', wintypes.BYTE),
        ('lfClipPrecision', wintypes.BYTE),
        ('lfQuality', wintypes.BYTE),
        ('lfPitchAndFamily', wintypes.BYTE),
        ('lfFaceName', wintypes.WCHAR * 32),
    ]


class NONCLIENTMETRICSW(ctypes.Structure):
    _fields_ = [
        ('cbSize', wintypes.UINT),
        ('iBorderWidth', ctypes.c_int),
        ('iScrollWidth', ctypes.c_int),
        ('iScrollHeight', ctypes.c_int),
        ('iCaptionWidth', ctypes.c_int),
        ('iCaptionHeight', ctypes.c_int),
        ('lfCaptionFont', LOGFONTW),
        ('iSmCaptionWidth', ctypes.c_int),
        ('iSmCaptionHeight', ctypes.c_int),
        ('lfSmCaptionFont', LOGFONTW),
        ('iMenuWidth', ctypes.c_int),
        ('iMenuHeight', ctypes.c_int),
        ('lfMenuFont', LOGFONTW),
        ('iStatusBarHeight', ctypes.c_int),
        ('lfStatusFont', LOGFONTW),
        ('lfMessageFont', LOGFONTW),
    ]


def _ui_font():
    """创建微软雅黑 9pt 字体。

    不用系统 lfMessageFont：本机可能被设成可变字体（如「阿里妈妈方圆体 VF」），
    绘制中文时全部变成方框。微软雅黑/宋体必定支持中文。
    """
    for face, height in (('Microsoft YaHei UI', -12), ('Microsoft YaHei', -12),
                         ('SimSun', -12)):
        try:
            lf = LOGFONTW()
            lf.lfHeight = height
            lf.lfWeight = 400
            lf.lfCharSet = 134  # GB2312_CHARSET，确保走中文字形
            lf.lfFaceName = face
            h = gdi32.CreateFontIndirectW(ctypes.byref(lf))
            if h:
                return h
        except Exception:
            pass
    return gdi32.GetStockObject(DEFAULT_GUI_FONT)


def _add_child(parent, cls, text, style, x, y, w, h, cid, font):
    hwnd = user32.CreateWindowExW(0, cls, text, style, x, y, w, h,
                                  parent, wintypes.HMENU(cid), None, None)
    if hwnd:
        user32.SendMessageW(hwnd, WM_SETFONT, font, 1)
    return hwnd


def install_dialog(default_dir, version='7.0'):
    """显示原生安装窗口，返回 (安装目录, 是否开机自启)；取消返回 None。"""
    state = {'ok': False, 'dir': '', 'auto': True, 'edit': None, 'chk': None}
    hinst = kernel32.GetModuleHandleW(None)
    # 类名带进程 ID，避免残留窗口导致类名冲突 / 复用旧窗口
    class_name = 'PSToolInstallDialog_%d' % os.getpid()
    bg_brush = user32.GetSysColorBrush(COLOR_BTNFACE)

    def wndproc(hwnd, msg, wparam, lparam):
        try:
            if msg == WM_CTLCOLORSTATIC:
                # Static 文字透明绘制在灰底上，去掉白块
                gdi32.SetBkMode(wparam, TRANSPARENT)
                gdi32.SetTextColor(wparam, 0x1A1A1A)
                return bg_brush or 0
            if msg == WM_CTLCOLORBTN:
                # 复选框（Button 类）同样去掉白底
                gdi32.SetBkMode(wparam, TRANSPARENT)
                return bg_brush or 0
            if msg == WM_CREATE:
                font = _ui_font()
                _add_child(hwnd, 'Static', '安装位置：',
                           WS_CHILD | WS_VISIBLE, 20, 22, 90, 20, 0, font)
                state['edit'] = _add_child(
                    hwnd, 'Edit', default_dir,
                    WS_CHILD | WS_VISIBLE | WS_BORDER | WS_TABSTOP | ES_AUTOHSCROLL,
                    20, 46, 385, 25, ID_EDIT, font)
                _add_child(hwnd, 'Button', '浏览…',
                           WS_CHILD | WS_VISIBLE | WS_TABSTOP,
                           415, 45, 85, 27, ID_BROWSE, font)
                state['chk'] = _add_child(
                    hwnd, 'Button', '开机自动启动',
                    WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_AUTOCHECKBOX,
                    20, 90, 160, 22, ID_AUTO, font)
                user32.SendMessageW(state['chk'], BM_SETCHECK, BST_CHECKED, 0)
                _add_child(hwnd, 'Static',
                           '共享文件夹与登录口令将自动生成，无需其它设置。',
                           WS_CHILD | WS_VISIBLE, 20, 122, 470, 20, 0, font)
                _add_child(hwnd, 'Button', '开始安装',
                           WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_DEFPUSHBUTTON,
                           20, 165, 130, 34, ID_INSTALL, font)
                _add_child(hwnd, 'Button', '取消',
                           WS_CHILD | WS_VISIBLE | WS_TABSTOP,
                           165, 165, 90, 34, ID_CANCEL, font)
                return 0
            if msg == WM_COMMAND:
                cid = wparam & 0xffff
                if cid == ID_BROWSE:
                    picked = select_dir('选择安装文件夹', '', hwnd)
                    if picked and state['edit']:
                        user32.SetWindowTextW(state['edit'], picked)
                    return 0
                if cid == ID_INSTALL:
                    buf = ctypes.create_unicode_buffer(1024)
                    user32.GetWindowTextW(state['edit'], buf, 1024)
                    state['dir'] = buf.value.strip()
                    state['auto'] = (state['chk'] is not None and
                                     user32.SendMessageW(state['chk'], BM_GETCHECK, 0, 0) == BST_CHECKED)
                    state['ok'] = True
                    user32.DestroyWindow(hwnd)
                    return 0
                if cid == ID_CANCEL:
                    user32.DestroyWindow(hwnd)
                    return 0
            if msg == WM_CLOSE:
                user32.DestroyWindow(hwnd)
                return 0
            if msg == WM_DESTROY:
                user32.PostQuitMessage(0)
                return 0
        except Exception:
            pass
        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    proc = WNDPROC(wndproc)  # 保持引用，避免被 GC
    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.style = CS_HREDRAW | CS_VREDRAW
    wc.lpfnWndProc = proc
    wc.cbClsExtra = 0
    wc.cbWndExtra = 0
    wc.hInstance = hinst
    wc.hIcon = None
    wc.hCursor = user32.LoadCursorW(None, ctypes.c_void_p(32512))  # IDC_ARROW
    wc.hbrBackground = bg_brush
    wc.lpszMenuName = None
    wc.lpszClassName = class_name
    wc.hIconSm = None
    user32.RegisterClassExW(ctypes.byref(wc))

    sw = user32.GetSystemMetrics(0)
    sh = user32.GetSystemMetrics(1)
    width, height = 520, 245
    x = max(0, (sw - width) // 2)
    y = max(0, (sh - height) // 2)
    hwnd = user32.CreateWindowExW(
        WS_EX_DLGMODALFRAME | WS_EX_WINDOWEDGE, class_name,
        '手机互传 桌面版 · 安装 v' + version,
        WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX,
        x, y, width, height, None, None, hinst, None)
    if not hwnd:
        return None
    user32.ShowWindow(hwnd, SW_SHOW)
    user32.UpdateWindow(hwnd)

    msg = MSG()
    while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(msg))
        user32.DispatchMessageW(ctypes.byref(msg))

    if not state['ok']:
        return None
    return state['dir'] or default_dir, state['auto']
