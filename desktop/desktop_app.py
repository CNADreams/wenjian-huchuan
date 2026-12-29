#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手机互传 原生桌面版 v11.2.1 —— 纯 Win32 主窗口（不依赖浏览器 / WebView2）

复用本地 8080 服务接口，提供与网页端一致的功能视图：
文件、分享、通知、群聊、设备、版本更新、后台设置。
v9.1：文件磁贴与卡片列表改为内存双缓冲整幅重绘并复用单个 GDI+ 画布，修复鼠标移动时闪屏。
v9.0：全套视觉资产重制——应用图标（app.ico 嵌入 exe 与窗口）、侧边栏品牌标、设置/分享/通知行的
      GDI+ 矢量图标、群聊头像、文件夹与扩展名徽标均改为抗锯齿矢量绘制。
v8.9：后台设置、分享、通知、群聊改为「每行自带操作」的卡片列表；文件磁贴新增右上角「···」操作入口。
手机端与网页端继续使用 serve.py 自带界面。
"""

import ctypes
import ctypes.wintypes as wintypes
import http.cookiejar
import json
import math
import os
import random
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

APP = '手机互传'
VER = '11.2.1'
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
ENUMPROC = ctypes.WINFUNCTYPE(BOOL, HWND, LPARAM)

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
    (user32.FindWindowW, [wintypes.LPCWSTR, wintypes.LPCWSTR], HWND),
    (user32.OpenClipboard, [HWND], BOOL),
    (user32.EmptyClipboard, [], BOOL),
    (user32.SetClipboardData, [UINT, PVOID], PVOID),
    (user32.GetClipboardData, [UINT], PVOID),
    (user32.CloseClipboard, [], BOOL),
    (gdi32.CreateFontIndirectW, [PVOID], PVOID),
    (gdi32.GetTextExtentPoint32W, [PVOID, wintypes.LPCWSTR, INT, PVOID], BOOL),
    (gdi32.CreateSolidBrush, [DWORD], PVOID),
    (gdi32.CreatePen, [INT, INT, DWORD], PVOID),
    (gdi32.SelectObject, [PVOID, PVOID], PVOID),
    (gdi32.DeleteObject, [PVOID], BOOL),
    (gdi32.RoundRect, [PVOID, INT, INT, INT, INT, INT, INT], BOOL),
    (gdi32.Rectangle, [PVOID, INT, INT, INT, INT], BOOL),
    (gdi32.MoveToEx, [PVOID, INT, INT, PVOID], BOOL),
    (gdi32.LineTo, [PVOID, INT, INT], BOOL),
    (gdi32.SetTextColor, [PVOID, DWORD], DWORD),
    (gdi32.SetBkColor, [PVOID, DWORD], DWORD),
    (gdi32.SetBkMode, [PVOID, INT], INT),
    (gdi32.GetStockObject, [INT], PVOID),
    (gdi32.Ellipse, [PVOID, INT, INT, INT, INT], BOOL),
    (gdi32.CreateCompatibleDC, [PVOID], PVOID),
    (gdi32.CreateCompatibleBitmap, [PVOID, INT, INT], PVOID),
    (gdi32.BitBlt, [PVOID, INT, INT, INT, INT, PVOID, INT, INT, DWORD], BOOL),
    (gdi32.DeleteDC, [PVOID], BOOL),
    (user32.SetScrollInfo, [HWND, INT, PVOID, BOOL], INT),
    (user32.GetDC, [HWND], PVOID),
    (user32.ReleaseDC, [HWND, PVOID], INT),
    (user32.GetScrollInfo, [HWND, INT, PVOID], BOOL),
    (user32.GetKeyState, [INT], ctypes.c_short),
    (user32.TrackMouseEvent, [PVOID], BOOL),
    (user32.DrawTextW, [PVOID, wintypes.LPCWSTR, INT, PVOID, UINT], INT),
    (user32.GetCursorPos, [PVOID], BOOL),
    (user32.ScreenToClient, [HWND, PVOID], BOOL),
    (user32.SetCapture, [HWND], HWND),
    (user32.ReleaseCapture, [], BOOL),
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
    (shell32.DragAcceptFiles, [HWND, BOOL], None),
    (shell32.DragQueryFileW, [PVOID, UINT, wintypes.LPWSTR, UINT], UINT),
    (shell32.DragFinish, [PVOID], None),
    (user32.InvalidateRect, [HWND, PVOID, BOOL], BOOL),
    (user32.SetWindowLongPtrW, [HWND, INT, PVOID], PVOID),
    (user32.CallWindowProcW, [PVOID, HWND, UINT, WPARAM, LPARAM], LRESULT),
    (user32.EnumChildWindows, [HWND, ENUMPROC, LPARAM], BOOL),
]
for _fn, _args, _ret in APIS:
    _fn.argtypes = _args
    _fn.restype = _ret

# GDI+：内置图片查看器绘制图片用（gdiplus.dll 随系统自带）
gdiplus = ctypes.WinDLL('gdiplus')


class GdiplusStartupInput(ctypes.Structure):
    _fields_ = [('GdiplusVersion', DWORD), ('DebugEventCallback', PVOID),
                ('SuppressBackgroundThread', BOOL), ('SuppressExternalCodecs', BOOL)]


gdiplus.GdiplusStartup.argtypes = [ctypes.POINTER(ctypes.c_size_t), PVOID, PVOID]
gdiplus.GdiplusStartup.restype = INT
gdiplus.GdipCreateBitmapFromFile.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(PVOID)]
gdiplus.GdipCreateBitmapFromFile.restype = INT
gdiplus.GdipGetImageWidth.argtypes = [PVOID, ctypes.POINTER(UINT)]
gdiplus.GdipGetImageWidth.restype = INT
gdiplus.GdipGetImageHeight.argtypes = [PVOID, ctypes.POINTER(UINT)]
gdiplus.GdipGetImageHeight.restype = INT
gdiplus.GdipCreateFromHDC.argtypes = [PVOID, ctypes.POINTER(PVOID)]
gdiplus.GdipCreateFromHDC.restype = INT
gdiplus.GdipGraphicsClear.argtypes = [PVOID, DWORD]
gdiplus.GdipGraphicsClear.restype = INT
gdiplus.GdipSetInterpolationMode.argtypes = [PVOID, INT]
gdiplus.GdipSetInterpolationMode.restype = INT
gdiplus.GdipDrawImageRectI.argtypes = [PVOID, PVOID, INT, INT, INT, INT]
gdiplus.GdipDrawImageRectI.restype = INT
gdiplus.GdipDeleteGraphics.argtypes = [PVOID]
gdiplus.GdipDeleteGraphics.restype = INT
gdiplus.GdipDisposeImage.argtypes = [PVOID]
gdiplus.GdipDisposeImage.restype = INT
gdiplus.GdipGetImageThumbnail.argtypes = [PVOID, UINT, UINT, ctypes.POINTER(PVOID), PVOID, PVOID]
gdiplus.GdipGetImageThumbnail.restype = INT

# ---- GDI+ 矢量图标绘制接口（亚像素抗锯齿） ----
gdiplus.GdipSetSmoothingMode.argtypes = [PVOID, INT]
gdiplus.GdipSetSmoothingMode.restype = INT
gdiplus.GdipCreateSolidFill.argtypes = [DWORD, ctypes.POINTER(PVOID)]
gdiplus.GdipCreateSolidFill.restype = INT
gdiplus.GdipDeleteBrush.argtypes = [PVOID]
gdiplus.GdipDeleteBrush.restype = INT
gdiplus.GdipFillRectangleI.argtypes = [PVOID, PVOID, INT, INT, INT, INT]
gdiplus.GdipFillRectangleI.restype = INT
gdiplus.GdipFillEllipse.argtypes = [PVOID, PVOID, ctypes.c_float, ctypes.c_float,
                                    ctypes.c_float, ctypes.c_float]
gdiplus.GdipFillEllipse.restype = INT
gdiplus.GdipDrawEllipse.argtypes = [PVOID, PVOID, ctypes.c_float, ctypes.c_float,
                                    ctypes.c_float, ctypes.c_float]
gdiplus.GdipDrawEllipse.restype = INT
gdiplus.GdipCreatePen1.argtypes = [DWORD, ctypes.c_float, INT, ctypes.POINTER(PVOID)]
gdiplus.GdipCreatePen1.restype = INT
gdiplus.GdipDeletePen.argtypes = [PVOID]
gdiplus.GdipDeletePen.restype = INT
gdiplus.GdipSetPenStartCap.argtypes = [PVOID, INT]
gdiplus.GdipSetPenStartCap.restype = INT
gdiplus.GdipSetPenEndCap.argtypes = [PVOID, INT]
gdiplus.GdipSetPenEndCap.restype = INT
gdiplus.GdipDrawLine.argtypes = [PVOID, PVOID] + [ctypes.c_float] * 4
gdiplus.GdipDrawLine.restype = INT
gdiplus.GdipDrawArc.argtypes = [PVOID, PVOID] + [ctypes.c_float] * 6
gdiplus.GdipDrawArc.restype = INT
gdiplus.GdipCreatePath.argtypes = [INT, ctypes.POINTER(PVOID)]
gdiplus.GdipCreatePath.restype = INT
gdiplus.GdipAddPathArc.argtypes = [PVOID] + [ctypes.c_float] * 6
gdiplus.GdipAddPathArc.restype = INT
gdiplus.GdipAddPathLine.argtypes = [PVOID] + [ctypes.c_float] * 4
gdiplus.GdipAddPathLine.restype = INT
gdiplus.GdipClosePathFigure.argtypes = [PVOID]
gdiplus.GdipClosePathFigure.restype = INT
gdiplus.GdipFillPath.argtypes = [PVOID, PVOID, PVOID]
gdiplus.GdipFillPath.restype = INT
gdiplus.GdipDrawPath.argtypes = [PVOID, PVOID, PVOID]
gdiplus.GdipDrawPath.restype = INT
gdiplus.GdipDeletePath.argtypes = [PVOID]
gdiplus.GdipDeletePath.restype = INT
gdiplus.GdipFillPolygonI.argtypes = [PVOID, PVOID, PVOID, INT, INT]
gdiplus.GdipFillPolygonI.restype = INT


class GPPOINTI(ctypes.Structure):
    _fields_ = [('x', ctypes.c_int), ('y', ctypes.c_int)]


def db_blit(dst_dc, mem_dc, bmp, old_bmp, w, h):
    """把内存位图一次性拷到窗口 DC，再释放离屏资源。"""
    gdi32.BitBlt(dst_dc, 0, 0, w, h, mem_dc, 0, 0, 0x00CC0020)
    gdi32.SelectObject(mem_dc, old_bmp)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem_dc)


def argb(col, a=255):
    """COLORREF(0x00BBGGRR) → GDI+ ARGB(0xAARRGGBB)：需交换红蓝通道。"""
    r = col & 255
    g = (col >> 8) & 255
    b = (col >> 16) & 255
    return (a << 24) | (r << 16) | (g << 8) | b


def blend_col(col, target, k):
    """把颜色 col 朝 target 混合 k（0..1），用于生成浅色底与描边。"""
    out = 0
    for sh in (0, 8, 16):
        c = (col >> sh) & 255
        t = (target >> sh) & 255
        out |= int(round(c + (t - c) * k)) << sh
    return out


def gp_open(hdc):
    """由 HDC 建 GDI+ 画布并开启抗锯齿；失败返回空指针值。"""
    if not gdip_start():
        return None
    g = PVOID()
    if gdiplus.GdipCreateFromHDC(hdc, ctypes.byref(g)) != 0 or not g:
        return None
    gdiplus.GdipSetSmoothingMode(g, 4)
    return g


def gp_brush(argb_col):
    br = PVOID()
    gdiplus.GdipCreateSolidFill(argb_col, ctypes.byref(br))
    return br


def gp_pen(argb_col, width=2.0, cap=2):
    pen = PVOID()
    gdiplus.GdipCreatePen1(argb_col, float(width), 0, ctypes.byref(pen))
    if cap:
        gdiplus.GdipSetPenStartCap(pen, cap)
        gdiplus.GdipSetPenEndCap(pen, cap)
    return pen


def gp_round_rect(g, x, y, w, h, r, fill=None, border=None, bw=1.0):
    path = PVOID()
    gdiplus.GdipCreatePath(0, ctypes.byref(path))
    d = float(r) * 2.0
    gdiplus.GdipAddPathArc(path, float(x), float(y), d, d, 180.0, 90.0)
    gdiplus.GdipAddPathArc(path, float(x + w - d), float(y), d, d, 270.0, 90.0)
    gdiplus.GdipAddPathArc(path, float(x + w - d), float(y + h - d), d, d, 0.0, 90.0)
    gdiplus.GdipAddPathArc(path, float(x), float(y + h - d), d, d, 90.0, 90.0)
    gdiplus.GdipClosePathFigure(path)
    if fill is not None:
        br = gp_brush(fill)
        gdiplus.GdipFillPath(g, br, path)
        gdiplus.GdipDeleteBrush(br)
    if border is not None:
        pen = gp_pen(border, bw, 0)
        gdiplus.GdipDrawPath(g, pen, path)
        gdiplus.GdipDeletePen(pen)
    gdiplus.GdipDeletePath(path)


def gp_line(g, pen, x1, y1, x2, y2):
    gdiplus.GdipDrawLine(g, pen, float(x1), float(y1), float(x2), float(y2))


def gp_poly(g, fill_argb, pts):
    arr = (GPPOINTI * len(pts))()
    for i, (px, py) in enumerate(pts):
        arr[i].x = int(round(px))
        arr[i].y = int(round(py))
    br = gp_brush(fill_argb)
    gdiplus.GdipFillPolygonI(g, br, arr, len(pts), 0)
    gdiplus.GdipDeleteBrush(br)


def draw_glyph(g, name, col, cx, cy):
    """在 42px 头像框内画约 20px 的线性/面性混合图标。"""
    c = argb(col)
    soft = argb(col, 38)
    pen = gp_pen(c, 2.0)
    if name == 'key':
        gdiplus.GdipDrawEllipse(g, pen, float(cx - 9.6), float(cy - 5.0), 9.6, 9.6)
        gp_line(g, pen, cx - 0.2, cy - 0.2, cx + 9.4, cy - 0.2)
        gp_line(g, pen, cx + 5.4, cy - 0.2, cx + 5.4, cy + 3.6)
        gp_line(g, pen, cx + 9.2, cy - 0.2, cx + 9.2, cy + 4.0)
    elif name == 'user':
        br = gp_brush(c)
        gdiplus.GdipFillEllipse(g, br, float(cx - 4.2), float(cy - 9.2), 8.4, 8.4)
        gdiplus.GdipDeleteBrush(br)
        gdiplus.GdipDrawArc(g, pen, float(cx - 8.2), float(cy + 1.4), 16.4, 13.2, 180.0, 180.0)
    elif name == 'shield':
        pts = [(cx, cy - 9.2), (cx + 8.0, cy - 5.4), (cx + 8.0, cy + 0.6),
               (cx, cy + 9.2), (cx - 8.0, cy + 0.6), (cx - 8.0, cy - 5.4)]
        gp_poly(g, soft, pts)
        for i in range(len(pts)):
            a = pts[i]
            b = pts[(i + 1) % len(pts)]
            gp_line(g, pen, a[0], a[1], b[0], b[1])
        gp_line(g, pen, cx - 3.4, cy - 0.4, cx - 0.6, cy + 2.4)
        gp_line(g, pen, cx - 0.6, cy + 2.4, cx + 4.0, cy - 2.6)
    elif name == 'device':
        gp_round_rect(g, cx - 6.2, cy - 9.2, 12.4, 18.4, 3.0, None, c, 2.0)
        br = gp_brush(c)
        gdiplus.GdipFillEllipse(g, br, float(cx - 1.3), float(cy + 4.2), 2.6, 2.6)
        gdiplus.GdipDeleteBrush(br)
        gp_line(g, pen, cx - 2.4, cy - 5.8, cx + 2.4, cy - 5.8)
    elif name == 'lock':
        gdiplus.GdipDrawArc(g, pen, float(cx - 4.4), float(cy - 10.0), 8.8, 12.0, 180.0, 180.0)
        gp_round_rect(g, cx - 7.2, cy - 1.0, 14.4, 10.6, 2.8, c)
        br = gp_brush(argb(blend_col(col, 0xFFFFFF, 0.88)))
        gdiplus.GdipFillEllipse(g, br, float(cx - 1.5), float(cy + 2.4), 3.0, 3.0)
        gdiplus.GdipDeleteBrush(br)
    elif name == 'image':
        gp_round_rect(g, cx - 9.2, cy - 7.4, 18.4, 14.8, 3.2, None, c, 2.0)
        br = gp_brush(c)
        gdiplus.GdipFillEllipse(g, br, float(cx - 5.8), float(cy - 4.4), 3.2, 3.2)
        gdiplus.GdipDeleteBrush(br)
        gp_line(g, pen, cx - 7.6, cy + 4.8, cx - 2.6, cy - 0.4)
        gp_line(g, pen, cx - 2.6, cy - 0.4, cx + 0.4, cy + 2.8)
        gp_line(g, pen, cx + 0.4, cy + 2.8, cx + 3.0, cy + 0.4)
        gp_line(g, pen, cx + 3.0, cy + 0.4, cx + 7.4, cy + 4.8)
    elif name == 'gear':
        gdiplus.GdipDrawEllipse(g, pen, float(cx - 4.4), float(cy - 4.4), 8.8, 8.8)
        for i in range(8):
            ang = math.radians(i * 45)
            ca, sa = math.cos(ang), math.sin(ang)
            gp_line(g, pen, cx + ca * 6.4, cy + sa * 6.4, cx + ca * 9.4, cy + sa * 9.4)
        br = gp_brush(c)
        gdiplus.GdipFillEllipse(g, br, float(cx - 1.6), float(cy - 1.6), 3.2, 3.2)
        gdiplus.GdipDeleteBrush(br)
    elif name == 'chip':
        gp_round_rect(g, cx - 6.0, cy - 6.0, 12.0, 12.0, 2.6, soft, c, 2.0)
        for off in (-3.2, 0.0, 3.2):
            gp_line(g, pen, cx + off, cy - 9.2, cx + off, cy - 6.0)
            gp_line(g, pen, cx + off, cy + 6.0, cx + off, cy + 9.2)
            gp_line(g, pen, cx - 9.2, cy + off, cx - 6.0, cy + off)
            gp_line(g, pen, cx + 6.0, cy + off, cx + 9.2, cy + off)
    elif name == 'globe':
        gdiplus.GdipDrawEllipse(g, pen, float(cx - 9.0), float(cy - 9.0), 18.0, 18.0)
        gp_line(g, pen, cx - 9.0, cy, cx + 9.0, cy)
        gdiplus.GdipDrawEllipse(g, pen, float(cx - 4.0), float(cy - 9.0), 8.4, 18.0)
    elif name == 'monitor':
        gp_round_rect(g, cx - 9.2, cy - 8.2, 18.4, 12.8, 2.8, None, c, 2.0)
        gp_line(g, pen, cx, cy + 4.6, cx, cy + 7.8)
        gp_line(g, pen, cx - 4.2, cy + 8.0, cx + 4.2, cy + 8.0)
    elif name == 'qr':
        for (qx, qy) in ((cx - 9.0, cy - 9.0), (cx + 4.0, cy - 9.0), (cx - 9.0, cy + 4.0)):
            gp_round_rect(g, qx, qy, 5.0, 5.0, 1.2, None, c, 1.8)
        br = gp_brush(c)
        for (qx, qy, qw) in ((cx - 1.2, cy - 1.2, 2.6), (cx + 5.4, cy + 5.4, 2.8),
                             (cx + 1.6, cy + 2.0, 2.0), (cx - 3.4, cy + 2.4, 2.2),
                             (cx + 2.4, cy - 3.2, 2.2)):
            gdiplus.GdipFillRectangleI(g, br, int(qx), int(qy), int(qw), int(qw))
        gdiplus.GdipDeleteBrush(br)
    elif name == 'folder':
        gp_round_rect(g, cx - 9.2, cy - 7.6, 9.0, 5.6, 1.8, c)
        gp_round_rect(g, cx - 9.2, cy - 4.6, 18.4, 11.8, 2.8, None, c, 2.0)
    elif name == 'trash':
        gp_line(g, pen, cx - 8.4, cy - 4.8, cx + 8.4, cy - 4.8)
        gp_line(g, pen, cx - 2.4, cy - 7.4, cx + 2.4, cy - 7.4)
        gp_line(g, pen, cx - 5.8, cy - 4.8, cx - 4.8, cy + 8.4)
        gp_line(g, pen, cx + 5.8, cy - 4.8, cx + 4.8, cy + 8.4)
        gp_line(g, pen, cx - 4.8, cy + 8.4, cx + 4.8, cy + 8.4)
        gp_line(g, pen, cx - 1.8, cy - 1.4, cx - 1.4, cy + 5.0)
        gp_line(g, pen, cx + 1.8, cy - 1.4, cx + 1.4, cy + 5.0)
    elif name == 'bell':
        gdiplus.GdipDrawArc(g, pen, float(cx - 6.2), float(cy - 8.4), 12.4, 14.0, 180.0, 180.0)
        gp_line(g, pen, cx - 6.2, cy - 1.4, cx - 7.6, cy + 4.0)
        gp_line(g, pen, cx + 6.2, cy - 1.4, cx + 7.6, cy + 4.0)
        gp_line(g, pen, cx - 7.6, cy + 4.0, cx + 7.6, cy + 4.0)
        gdiplus.GdipDrawArc(g, pen, float(cx - 2.2), float(cy + 4.2), 4.4, 4.6, 0.0, 180.0)
    gdiplus.GdipDeletePen(pen)


# 16 进制等价颜色常量（本表在模块导入期构建，不能调用后文才定义的 rgb()）
AV_COLORS = {
    'key': 15755317, 'user': 5938718, 'shield': 2851545,          # 蓝 / 绿 / 橙
    'device': 15025771, 'lock': 10507460, 'image': 11046924,      # 紫 / 粉 / 青
    'gear': 9203292, 'chip': 2851545, 'globe': 15755317,          # 灰蓝 / 橙 / 蓝
    'monitor': 11046924, 'qr': 9203292, 'folder': 2851545,        # 青 / 灰蓝 / 橙
    'trash': 2851545, 'bell': 15755317,
}


def icon_av(name):
    """按语义名生成行图标头像规格：{'icon': 名称, 'color': 颜色}。"""
    return {'icon': name, 'color': AV_COLORS.get(name, COL_ACCENT)}


def draw_avatar(hdc, av, x, y, size=42, g=None):
    """42px 行头像：矢量图标（浅色圆角底+线性图标）或文字头像（纯色圆角底+白字）。
    g 可传入调用方已建好的 GDI+ 画布以复用，此时本函数不销毁它。"""
    if not av:
        return
    if isinstance(av, dict):
        text, icon, col = av.get('text'), av.get('icon'), av.get('color', COL_ACCENT)
    else:
        text, icon, col = av[0], None, av[1]
    r = size * 0.30
    own = g is None
    if own:
        g = gp_open(hdc)
    if icon:
        if g:
            gp_round_rect(g, x, y, size, size, r, argb(blend_col(col, 0xFFFFFF, 0.88)),
                          argb(blend_col(col, 0xFFFFFF, 0.72)), 1.2)
            draw_glyph(g, icon, col, x + size / 2.0, y + size / 2.0)
            if own:
                gdiplus.GdipDeleteGraphics(g)
        else:
            br = gdi32.CreateSolidBrush(blend_col(col, 0xFFFFFF, 0.88))
            ob = gdi32.SelectObject(hdc, br)
            gdi32.RoundRect(hdc, x, y, x + size, y + size, int(r * 2), int(r * 2))
            gdi32.SelectObject(hdc, ob)
            gdi32.DeleteObject(br)
        return
    if g:
        gp_round_rect(g, x, y, size, size, r, argb(col),
                      argb(blend_col(col, 0x000000, 0.12)), 1.2)
        if own:
            gdiplus.GdipDeleteGraphics(g)
    else:
        br = gdi32.CreateSolidBrush(col)
        ob = gdi32.SelectObject(hdc, br)
        gdi32.RoundRect(hdc, x, y, x + size, y + size, int(r * 2), int(r * 2))
        gdi32.SelectObject(hdc, ob)
        gdi32.DeleteObject(br)
    gdi32.SetBkMode(hdc, TRANSPARENT)
    gdi32.SetTextColor(hdc, COL_CARD)
    of = gdi32.SelectObject(hdc, FONT_BOLD)
    ar = RECT(x, y, x + size, y + size)
    user32.DrawTextW(hdc, str(text or '')[:1], -1, ctypes.byref(ar),
                     DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
    gdi32.SelectObject(hdc, of)


def draw_app_logo(hdc, x, y, size):
    """品牌图标：蓝色圆角方 + 白色双向传输箭头（与 app.ico 同一设计）。"""
    g = gp_open(hdc)
    if not g:
        return
    gp_round_rect(g, x, y, size, size, size * 0.30, argb(COL_ACCENT))
    pen = gp_pen(argb(COL_CARD), max(1.6, size * 0.075))
    s = size / 30.0
    gp_line(g, pen, x + 8.6 * s, y + 11.0 * s, x + 18.4 * s, y + 11.0 * s)
    gp_poly(g, argb(COL_CARD), [(x + 17.2 * s, y + 6.0 * s), (x + 23.4 * s, y + 11.0 * s),
                                (x + 17.2 * s, y + 16.0 * s)])
    gp_line(g, pen, x + 11.6 * s, y + 19.0 * s, x + 21.4 * s, y + 19.0 * s)
    gp_poly(g, argb(COL_CARD), [(x + 12.8 * s, y + 14.0 * s), (x + 6.6 * s, y + 19.0 * s),
                                (x + 12.8 * s, y + 24.0 * s)])
    gdiplus.GdipDeletePen(pen)
    gdiplus.GdipDeleteGraphics(g)


def app_icon_handle():
    """优先取 exe 内嵌图标（资源号 1），取不到时回退系统默认图标。"""
    try:
        res = ctypes.cast(ctypes.c_void_p(1), wintypes.LPCWSTR)
        h = user32.LoadIconW(kernel32.GetModuleHandleW(None), res)
        if h:
            return h
    except Exception:
        pass
    return user32.LoadIconW(None, wintypes.LPCWSTR(IDI_APPLICATION))


_GDIP = {'token': ctypes.c_size_t(0), 'ready': False}


def gdip_start():
    """进程内只启动一次 GDI+。"""
    if _GDIP['ready']:
        return True
    inp = GdiplusStartupInput(1, None, False, False)
    st = gdiplus.GdiplusStartup(ctypes.byref(_GDIP['token']), ctypes.byref(inp), None)
    _GDIP['ready'] = (st == 0)
    return _GDIP['ready']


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
    # 64 位下 idFrom 是 UINT_PTR（8 字节）；误按 4 字节会导致 code 读成 0，双击/右键/自绘通知全部失效
    _fields_ = [('hwndFrom', HWND), ('idFrom', ctypes.c_size_t), ('code', INT)]


class DRAWITEMSTRUCT(ctypes.Structure):
    _fields_ = [('CtlType', UINT), ('CtlID', UINT), ('itemID', UINT), ('itemAction', UINT),
                ('itemState', UINT), ('hwndItem', HWND), ('hDC', PVOID), ('rcItem', RECT),
                ('itemData', ctypes.c_size_t)]


class NMCUSTOMDRAW(ctypes.Structure):
    _fields_ = [('hdr', NMHDR), ('dwDrawStage', DWORD), ('hdc', PVOID), ('rc', RECT),
                ('dwItemSpec', ctypes.c_size_t), ('uItemState', UINT), ('lItemlParam', LPARAM)]


class SCROLLINFO(ctypes.Structure):
    _fields_ = [('cbSize', UINT), ('fMask', UINT), ('nMin', INT), ('nMax', INT),
                ('nPage', UINT), ('nPos', INT), ('nTrackPos', INT)]


class TRACKMOUSEEVENT(ctypes.Structure):
    _fields_ = [('cbSize', DWORD), ('dwFlags', DWORD), ('hwndTrack', HWND), ('dwHoverTime', DWORD)]


class LVHITTESTINFO(ctypes.Structure):
    _fields_ = [('pt', wintypes.POINT), ('flags', UINT), ('iItem', INT),
                ('iSubItem', INT), ('iGroup', INT), ('cGroup', UINT)]


# ---------- 常量 ----------
WS_OVERLAPPEDWINDOW = 0x00CF0000
WS_VISIBLE = 0x10000000
WS_CHILD = 0x40000000
WS_TABSTOP = 0x00010000
WS_BORDER = 0x00800000
WS_VSCROLL = 0x00200000
WS_GROUP = 0x00020000
BS_RADIOBUTTON = 0x00000004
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
LVM_SETITEMSTATE = 0x102B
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
LVIF_STATE = 0x0008
LVIS_FOCUSED = 0x0001
LVIS_SELECTED = 0x0002
WM_CREATE = 0x0001
WM_KILLFOCUS = 0x0008
WM_KEYDOWN = 0x0100
WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_LBUTTONDBLCLK = 0x0203
WM_RBUTTONDOWN = 0x0204
WM_RBUTTONUP = 0x0205
WM_SETFOCUS = 0x0007
WM_VSCROLL = 0x0115
WM_MOUSEWHEEL = 0x020A
WM_MOUSELEAVE = 0x02A3
WM_DROPFILES = 0x0233
VK_RETURN = 0x0D
VK_SHIFT = 0x10
VK_CONTROL = 0x11
SB_VERT = 1
SB_LINEUP = 0
SB_LINEDOWN = 1
SB_PAGEUP = 2
SB_PAGEDOWN = 3
SB_THUMBPOSITION = 4
SB_THUMBTRACK = 5
SB_TOP = 6
SB_BOTTOM = 7
SIF_RANGE = 0x1
SIF_PAGE = 0x2
SIF_POS = 0x4
SIF_TRACKPOS = 0x10
DT_WORDBREAK = 0x0010
VK_ESCAPE = 0x1B
VK_LEFT = 0x25
VK_RIGHT = 0x27
GWLP_WNDPROC = -4
# 与服务端 serve.py 的 IMAGE_EXT / VIDEO_EXT 保持一致
IMG_NATIVE_EXT = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tif', '.tiff'}
IMAGE_EXT = IMG_NATIVE_EXT | {'.webp', '.heic', '.heif'}
VIDEO_EXT = {'.mp4', '.m4v', '.mov', '.mkv', '.webm', '.avi', '.3gp', '.ts', '.flv', '.wmv'}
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
EM_SCROLLCARET = 0x00B7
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

def rgb(r, g, b):
    return r | (g << 8) | (b << 16)


# 主题配色：跟随系统（注册表 AppsUseLightTheme）/浅色/深色，
# 偏好存 desktop_prefs.json 的 theme 字段，切换后重启生效（画刷在启动时创建）。
try:
    from ps_desktop_common import (palette_for as _palette_for,
                                   normalize_theme_mode as _norm_theme,
                                   check_update as _check_update,
                                   THEME_TXT as _THEME_TXT)
except ImportError:
    try:
        from desktop.ps_desktop_common import (palette_for as _palette_for,
                                               normalize_theme_mode as _norm_theme,
                                               check_update as _check_update,
                                               THEME_TXT as _THEME_TXT)
    except ImportError:  # 单文件部署降级：固定浅色、无更新检查
        _THEME_TXT = {'system': '跟随系统', 'light': '浅色', 'dark': '深色'}

        def _norm_theme(v):
            return v if v in _THEME_TXT else 'system'

        def _palette_for(mode, sys_dark=None):
            return {'BG': rgb(243, 245, 249), 'CARD': rgb(255, 255, 255),
                    'CARD2': rgb(246, 248, 251), 'LINE': rgb(228, 232, 240),
                    'TXT': rgb(20, 25, 34), 'SUB': rgb(121, 131, 154),
                    'ACCENT': rgb(53, 104, 240), 'ACCENT_DK': rgb(43, 86, 207),
                    'ACCENT2': rgb(233, 239, 255), 'DANGER': rgb(221, 71, 71),
                    'DANGER2': rgb(253, 238, 238),
                    'DANGER_LINE': rgb(247, 212, 212),
                    'ROW_ALT': rgb(250, 251, 253)}

        def _check_update(ver, opener=None, timeout=6):
            return None


def _early_prefs():
    try:
        path = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')),
                            APP, 'desktop_prefs.json')
        with open(path, encoding='utf-8') as f:
            obj = json.load(f)
        return obj if isinstance(obj, dict) else {}
    except (OSError, ValueError):
        return {}


THEME_MODE = _norm_theme(_early_prefs().get('theme'))
_PAL = _palette_for(THEME_MODE)
COL_BG = _PAL['BG']
COL_CARD = _PAL['CARD']
COL_CARD2 = _PAL['CARD2']
COL_LINE = _PAL['LINE']
COL_TXT = _PAL['TXT']
COL_SUB = _PAL['SUB']
COL_ACCENT = _PAL['ACCENT']
COL_ACCENT_DK = _PAL['ACCENT_DK']
COL_ACCENT2 = _PAL['ACCENT2']
COL_DANGER = _PAL['DANGER']
COL_DANGER2 = _PAL['DANGER2']
COL_DANGER_LINE = _PAL['DANGER_LINE']
COL_ROW_ALT = _PAL['ROW_ALT']

SP_NORMAL = 0
SP_DRAWITEM = 0x002B
SS_OWNERDRAW = 0x0000000D
ODT_STATIC = 5
SP_CTLCOLORSTATIC = 0x0138
SP_RCLICK = -5           # NM_RCLICK = NM_FIRST - 5
SP_CUSTOMDRAW = -12
SP_PREPAINT = 1
SP_ITEMDRAW = 0x00010001
SP_NEWFONT = 0x0002
SP_NOTIFYITEMDRAW = 0x0010
SP_SELECTED = 0x0002
LVM_SETBKCOLOR = 0x1001
LVM_SETTEXTCOLOR = 0x1024
LVM_SETTEXTBKCOLOR = 0x1026
LVM_HITTEST = 0x1012
BS_OWNERDRAW = 0x0000000B
ODS_SELECTED = 0x0001
ODS_DISABLED = 0x0004
ODT_BUTTON = 4
DT_LEFT = 0x00000000
DT_CENTER = 0x00000001
DT_VCENTER = 0x00000004
DT_SINGLELINE = 0x00000020
DT_NOPREFIX = 0x0000800
FOREGROUND_BLUE = 1
TRANSPARENT = 1
WS_POPUP = 0x80000000
WS_EX_TOPMOST = 0x00000008
WS_EX_TOOLWINDOW = 0x00000080
DRAW_CHROME_MARGIN = 12


def make_font(size, weight=400):
    lf = LOGFONTW()
    lf.lfHeight = size
    lf.lfWeight = weight
    lf.lfCharSet = 1
    lf.lfFaceName = 'Microsoft YaHei UI'
    return gdi32.CreateFontIndirectW(ctypes.byref(lf))


FONT = make_font(-14)
FONT_BOLD = make_font(-14, 700)
FONT_SMALL = make_font(-12)
FONT_BRAND = make_font(-19, 700)
FONT_EXT = make_font(-19, 700)
BG_BRUSH = gdi32.CreateSolidBrush(COL_BG)
CARD_BRUSH = gdi32.CreateSolidBrush(COL_CARD)
B_STYLE = {}
B_STYLE[1102] = 'primary'
B_STYLE[1103] = 'default'

# ---------- 控件编号 ----------
CID_NAV_FILES, CID_NAV_SHARE, CID_NAV_NOTICE, CID_NAV_CHAT, CID_NAV_DEV, CID_NAV_ABOUT, CID_NAV_ADMIN = range(20001, 20008)
CID_UPLOAD, CID_MKDIR, CID_DOWNLOAD, CID_OPEN, CID_RENAME, CID_DELETE = 1001, 1002, 1003, 1004, 1005, 1006
CID_SEARCH, CID_RECYCLE, CID_UP, CID_RESTORE, CID_PURGE, CID_ALL, CID_ZIP, CID_REFRESH = 1007, 1008, 1009, 1010, 1011, 1015, 1016, 1017
CID_UPBAR = 1018
CID_ADDR, CID_STATUS, CID_LIST = 1020, 1021, 1030
CID_INPUT_EDIT, CID_INPUT_OK, CID_INPUT_CANCEL = 1101, 1102, 1103
CID_S_COPY, CID_S_QR, CID_S_GENPWD, CID_S_COPYPWD, CID_S_WEB, CID_S_SMB, CID_S_REFRESH = 2101, 2102, 2103, 2104, 2105, 2106, 2107
CID_S_INFO = 2110
CID_S_QRREF, CID_S_QRIMG, CID_S_QRLBL = 2111, 2112, 2113
CID_N_APPROVE, CID_N_REJECT, CID_N_SEEN, CID_N_REFRESH, CID_N_CLEAR = 2201, 2202, 2203, 2204, 2205
CID_N_LIST, CID_N_DELREQ = 2210, 2211
CID_C_SEND, CID_C_REFRESH, CID_C_GRPADD, CID_C_GRPRENAME, CID_C_GRPDEL = 2301, 2302, 2303, 2304, 2305
CID_C_CLEAR, CID_C_MEMADD, CID_C_MEMDEL, CID_C_IMG = 2306, 2307, 2308, 2309
CID_C_SCOPE, CID_C_MSG, CID_C_INPUT, CID_C_MSGS, CID_C_GROUPS = 2310, 2311, 2312, 2313, 2314
CID_C_TITLE = 2315
CID_D_APPROVE, CID_D_DENY, CID_D_NOTE, CID_D_PIN, CID_D_STRICT = 2401, 2402, 2403, 2404, 2405
CID_D_UNBAN, CID_D_BAN, CID_D_REFRESH = 2406, 2407, 2408
CID_D_LIST, CID_D_BANS = 2410, 2411
CID_D_NEW, CID_D_ACC, CID_D_LOGIN, CID_D_AUDIT = 2409, 2420, 2421, 2422
CID_D_TEMP = 2423
CID_A_CHECK, CID_A_HOME, CID_A_USAGE = 2501, 2502, 2503
CID_A_INFO = 2510
CID_M_PW, CID_M_GUEST, CID_M_BANCFG, CID_M_LOCK, CID_M_UNLOCK = 2601, 2602, 2603, 2604, 2605
CID_M_CACHE, CID_M_DIAG, CID_M_REFRESH = 2606, 2607, 2608
CID_M_INFO = 2610
CID_SYS_REFRESH, CID_SYS_INFO = 2631, 2630
CID_USER_BTN, CID_SYS_GEAR = 2641, 2642

NAV = [
    ('文件', CID_NAV_FILES), ('分享', CID_NAV_SHARE), ('通知', CID_NAV_NOTICE),
    ('群聊', CID_NAV_CHAT), ('账号', CID_NAV_DEV), ('版本更新', CID_NAV_ABOUT),
    ('后台设置', CID_NAV_ADMIN),
]
VIEW_OF_NAV = {cid: name for name, cid in
               [('files', CID_NAV_FILES), ('share', CID_NAV_SHARE), ('notice', CID_NAV_NOTICE),
                ('chat', CID_NAV_CHAT), ('devices', CID_NAV_DEV), ('about', CID_NAV_ABOUT),
                ('admin', CID_NAV_ADMIN)]}

CFG_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), APP)
COOKIE_FILE = os.path.join(CFG_DIR, '.native_cookie')
DEVID_FILE = os.path.join(CFG_DIR, '.native_devid')

TLS_ENABLED = (os.environ.get('PS_TLS') or '').strip() == '1'
SCHEME = 'https' if TLS_ENABLED else 'http'
_TLS_CTX = None
if TLS_ENABLED:
    import ssl
    _TLS_CTX = ssl._create_unverified_context()  # 仅用于本机自签证书的 127.0.0.1 回环连接

STATE = {
    'base': '%s://127.0.0.1:8080' % SCHEME,
    'hwnd': None, 'view': 'files', 'file_mode': 'files',
    'cur': '', 'entries': [], 'texts': [],
    'nav': [], 'reg': {}, 'active': None,
    'devid': '', 'chats': [], 'groups': [], 'devs': [], 'delreq': [], 'notes': [],
    'scope': '', 'scope_names': [], 'notice_rows': [], 'qr_png': b'', 'qr_tmp': '', 'qr_for': '', 'grid': None,
    'who': '管理员', 'who_role': 'owner', 'who_acc': False, 'share_root': '',
    'accounts': [], 'account_logins': [], 'audit_rows': [], 'account_filter': '',
}

JAR = http.cookiejar.CookieJar()
OPENER = urllib.request.build_opener(
    urllib.request.HTTPCookieProcessor(JAR),
    urllib.request.HTTPSHandler(context=_TLS_CTX),
)
OPENER.addheaders = [('User-Agent', 'PhoneShare-Native/10.0')]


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
        user32.GetWindowTextW(hwnd, ctypes.cast(buf, wintypes.LPWSTR), maxlen)
    else:
        user32.GetDlgItemTextW(hwnd, cid, ctypes.cast(buf, wintypes.LPWSTR), maxlen)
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
                candidates.append('%s://127.0.0.1:%s' % (SCHEME, obj['port']))
            else:
                s = f.read().strip()
                if s.isdigit():
                    candidates.append('%s://127.0.0.1:' % SCHEME + s)
        except Exception:
            pass
    candidates += ['%s://127.0.0.1:%d' % (SCHEME, p) for p in (8080, 8081, 8082)]
    for base in dict.fromkeys(candidates):
        STATE['base'] = base
        JAR.clear()
        try:
            with OPENER.open(base + '/api/settings', timeout=1.5) as r:
                if r.status == 200:
                    return base
        except urllib.error.HTTPError as e:
            if e.code in (401, 403):
                return base
        except Exception:
            pass
    return STATE['base']


def api(method, path, data=None, ctype=None, binary=False, timeout=60):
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
        with OPENER.open(req, timeout=timeout) as resp:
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


def post(_path, **kwargs):
    # 服务端 query() 只解析网址参数与 JSON 请求体，表单编码会被忽略，故统一发 JSON
    return api('POST', _path, data=json.dumps(kwargs, ensure_ascii=False).encode('utf-8'),
               ctype='application/json')


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


# -*- coding: utf-8 -*-
# 桌面软件级偏好：缓存目录 / 关闭行为 / 开机自启（插入到 login_flow 之前）
PREFS_FILE = os.path.join(CFG_DIR, 'desktop_prefs.json')
QUIT_FILE = os.path.join(CFG_DIR, '.quit_request')
PREFS = {'cache_dir': '', 'close_action': 'ask', 'theme': 'system',
         'update_check': True}
RUN_KEY = r'Software\Microsoft\Windows\CurrentVersion\Run'
RUN_NAME = '手机互传'
CLOSE_TXT = {'ask': '每次询问', 'background': '最小化到托盘（后台运行）', 'exit': '退出整个程序'}


def load_prefs():
    """读取桌面偏好；配置文件缺失时立即落盘默认设置，便于后续修改稳定保存。"""
    d = {'cache_dir': '', 'close_action': 'ask', 'theme': 'system',
         'update_check': True}
    bad = False
    try:
        with open(PREFS_FILE, encoding='utf-8') as f:
            obj = json.load(f)
        if isinstance(obj, dict):
            if isinstance(obj.get('cache_dir'), str):
                d['cache_dir'] = obj['cache_dir']
            if obj.get('close_action') in CLOSE_TXT:
                d['close_action'] = obj['close_action']
            d['theme'] = _norm_theme(obj.get('theme'))
            if isinstance(obj.get('update_check'), bool):
                d['update_check'] = obj['update_check']
    except FileNotFoundError:
        pass
    except (OSError, ValueError):
        bad = True
    PREFS.update(d)
    if bad:
        log_status('本地设置文件损坏，已按默认设置运行；重新修改后将覆盖恢复')
    elif not os.path.isfile(PREFS_FILE):
        save_prefs()
    return PREFS


def save_prefs():
    """原子写入并读回校验，避免更新或异常退出导致缓存目录设置丢失。"""
    try:
        os.makedirs(CFG_DIR, exist_ok=True)
        tmp = PREFS_FILE + '.tmp'
        payload = {'cache_dir': str(PREFS.get('cache_dir') or ''),
                   'close_action': str(PREFS.get('close_action') or 'ask'),
                   'theme': _norm_theme(PREFS.get('theme')),
                   'update_check': bool(PREFS.get('update_check', True))}
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, PREFS_FILE)
        with open(PREFS_FILE, encoding='utf-8') as f:
            back = json.load(f)
        if back.get('cache_dir') != payload['cache_dir'] or \
                back.get('close_action') != payload['close_action'] or \
                back.get('theme') != payload['theme'] or \
                back.get('update_check') != payload['update_check']:
            raise OSError('写入后校验不一致')
        return True
    except (OSError, ValueError) as ex:
        log_status('保存本地设置失败：%s' % ex)
        return False


def cache_dir():
    """本机缓存目录（缩略图原图缓存、分享二维码等临时文件），可在「系统设置」更换。

    默认落在程序数据目录（经 AppData 联接指向 D 盘），避免更新或重建偏好后回到 C 盘 TEMP；
    仅当数据目录不可写时才回退到系统临时目录。
    """
    data_cache = os.path.join(CFG_DIR, '预览缓存')
    d = (PREFS.get('cache_dir') or '').strip() or data_cache
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        pass
    try:
        os.makedirs(data_cache, exist_ok=True)
        return data_cache
    except OSError:
        d = os.path.join(os.environ.get('TEMP', os.path.expanduser('~')), '手机互传预览')
        try:
            os.makedirs(d, exist_ok=True)
        except OSError:
            pass
        return d


def app_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def launcher_exe():
    candidates = [os.path.join(app_dir(), '手机互传.exe')]
    extra = (os.environ.get('PS_INSTALL_DIR') or '').strip()
    if extra:
        candidates.append(os.path.join(extra, '手机互传.exe'))
    for p in candidates:
        if os.path.isfile(p):
            return p
    return candidates[0]


def autostart_state():
    """开机自启是否开启：读当前用户 Run 启动项（与启动器同一值名）。"""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            v, _t = winreg.QueryValueEx(k, RUN_NAME)
        return bool(str(v).strip())
    except Exception:
        return False


def autostart_set(on):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ,
                                  '"%s" --background' % launcher_exe())
            else:
                try:
                    winreg.DeleteValue(k, RUN_NAME)
                except FileNotFoundError:
                    pass
        return True
    except Exception as ex:
        msgbox('设置开机自启失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
        return False


CID_LOGIN_ID, CID_LOGIN_PW, CID_LOGIN_OK, CID_LOGIN_CANCEL = 1201, 1202, 1203, 1204
CB_ADDSTRING = 0x0143
CB_GETCURSEL = 0x0147
CB_SETCURSEL = 0x014E
CBS_DROPDOWNLIST = 0x0003


def fetch_account_names():
    """取服务端已启用的访问账号名单（登录页「登录人选择」用，不含任何敏感信息）。"""
    ok, obj, _ = api('GET', '/api/account_names')
    if ok and obj.get('ok'):
        return [str(x) for x in obj.get('names', []) if x]
    return []


def do_login(uname, pw):
    """提交登录（用户名留空=管理员口令登录），成功则保存本地凭证。"""
    JAR.clear()
    payload = {'k': pw}
    if uname:
        payload['u'] = uname
    body = urllib.parse.urlencode(payload).encode('utf-8')
    op = urllib.request.build_opener(_NoRedirect(),
                                     urllib.request.HTTPCookieProcessor(JAR))
    req = urllib.request.Request(
        STATE['base'] + '/login', data=body, method='POST',
        headers={'Content-Type': 'application/x-www-form-urlencoded',
                 'User-Agent': 'PhoneShare-Native/' + VER})
    try:
        with op.open(req, timeout=15) as resp:
            status = resp.status
            resp.read()
    except urllib.error.HTTPError as e:
        status = e.code
        e.read()
    except (urllib.error.URLError, OSError) as e:
        msgbox('无法连接本地服务：%s' % e, TITLE, MB_OK | MB_ICONERROR)
        return False
    has_auth = any(c.name == 'psauth' for c in JAR)
    if status in (200, 303) and has_auth:
        for c in JAR:
            if c.name == 'psauth':
                save_cookie_value(c.value)
        return True
    return False


def refresh_who():
    """向后端确认当前登录身份（管理员 / 某个访问账号 / 访客），并更新侧边栏按钮。"""
    ok, obj, _ = api('GET', '/api/whoami')
    if ok and obj.get('ok'):
        STATE['who'] = obj.get('name') or '管理员'
        STATE['who_role'] = obj.get('role') or 'owner'
        STATE['who_acc'] = bool(obj.get('is_account'))
        STATE['who_perms'] = list(obj.get('perms') or [])
    update_who_button()
    apply_permissions()
    return STATE.get('who', '管理员')


def update_who_button():
    h = user32.GetDlgItem(STATE['hwnd'], CID_USER_BTN) if STATE.get('hwnd') else None
    if not h:
        return
    user32.InvalidateRect(h, None, True)


def perm_allows(kind):
    """当前登录身份是否具备某项权限（view/download/upload/message）。"""
    if STATE.get('who_role', 'owner') == 'owner':
        return True
    return kind in set(STATE.get('who_perms') or [])


def apply_permissions():
    if not STATE.get('hwnd'):
        return
    for cid, _h, _text in STATE.get('nav', []):
        if cid == CID_NAV_CHAT:
            user32.ShowWindow(_h, SW_SHOW if perm_allows('message') else SW_HIDE)
    if STATE.get('view') == 'files':
        update_file_toolbar()
        return
    # 「上传 / 下载 / 打包下载」属于文件页工具栏：在其它页面必须保持隐藏，
    # 否则它们会残留在页面上并盖住当前页的按钮（账号页的「新建账号」曾被「上传」压住，
    # 点「新建账号」实际触发的是上传，进而报 ctypes 类型错误）。
    for cid in (CID_UPLOAD, CID_DOWNLOAD, CID_ZIP):
        h = user32.GetDlgItem(STATE['hwnd'], cid) if STATE.get('hwnd') else None
        if h:
            user32.ShowWindow(h, SW_HIDE)


def login_dialog(owner, preset=None):
    """登录对话框：先选登录人（管理员或某个访问账号），再输入对应密码。
    返回 (用户名, 密码)，用户名留空表示管理员；取消返回 None。"""
    names = fetch_account_names()
    items = ['管理员（主账号）'] + ['%s（访问账号）' % n for n in names]
    sel = 0
    if preset and preset != '管理员' and preset in names:
        sel = names.index(preset) + 1
    result = {'val': None}
    W, CW = 440, 424
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = CARD_BRUSH
    WC.lpszClassName = 'PhoneShareLoginDlg_' + uuid.uuid4().hex[:8]

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            pr = make_ctrl('Static', '选择登录人，并输入对应密码：', SS_LEFT, 18, 14, CW - 36, 22, hwnd, 0)
            if FONT:
                user32.SendMessageW(pr, WM_SETFONT, FONT, 1)
            lb = make_ctrl('ComboBox', '', CBS_DROPDOWNLIST | WS_VSCROLL | WS_TABSTOP,
                           18, 42, CW - 36, 180, hwnd, CID_LOGIN_ID)
            for it in items:
                user32.SendMessageW(lb, CB_ADDSTRING, 0, ctypes.c_wchar_p(it))
            user32.SendMessageW(lb, CB_SETCURSEL, sel, 0)
            ed = make_ctrl('Edit', '', WS_BORDER | WS_TABSTOP | ES_PASSWORD | ES_AUTOHSCROLL,
                           18, 80, CW - 36, 30, hwnd, CID_LOGIN_PW)
            tip = make_ctrl('Static', '管理员填管理员口令；访问账号填该账号密码', SS_LEFT,
                            18, 116, CW - 36, 20, hwnd, 0)
            bw = 96
            make_ctrl('Button', '登录', BS_OWNERDRAW | WS_TABSTOP,
                      CW - 18 - bw * 2 - 10, 144, bw, 36, hwnd, CID_LOGIN_OK)
            make_ctrl('Button', '取消', BS_OWNERDRAW | WS_TABSTOP,
                      CW - 18 - bw, 144, bw, 36, hwnd, CID_LOGIN_CANCEL)
            if FONT_SMALL:
                user32.SendMessageW(lb, WM_SETFONT, FONT, 1)
                user32.SendMessageW(tip, WM_SETFONT, FONT_SMALL, 1)
            if FONT:
                user32.SendMessageW(ed, WM_SETFONT, FONT, 1)
            user32.SetFocus(ed)
            return 0
        if message == SP_DRAWITEM:
            try:
                dis = ctypes.cast(lparam, ctypes.POINTER(DRAWITEMSTRUCT)).contents
                if dis.CtlType == ODT_BUTTON:
                    draw_button(dis)
            except Exception:
                pass
            return 1
        if message == SP_CTLCOLORSTATIC:
            gdi32.SetTextColor(wparam, COL_TXT)
            gdi32.SetBkColor(wparam, COL_CARD)
            return CARD_BRUSH
        if message == WM_ERASEBKGND:
            rc = RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rc))
            user32.FillRect(wparam, ctypes.byref(rc), CARD_BRUSH)
            return 1
        if message == WM_COMMAND:
            cid = wparam & 0xFFFF
            if cid == CID_LOGIN_ID and ((wparam >> 16) & 0xFFFF) == 1:
                user32.SetFocus(user32.GetDlgItem(hwnd, CID_LOGIN_PW))
                return 0
            if cid == CID_LOGIN_OK:
                idx = user32.SendMessageW(user32.GetDlgItem(hwnd, CID_LOGIN_ID), CB_GETCURSEL, 0, 0)
                pw = get_text(hwnd, CID_LOGIN_PW)
                if not pw:
                    msgbox('请输入密码', TITLE, MB_OK | MB_ICONWARNING, hwnd)
                    return 0
                uname = '' if idx <= 0 or idx > len(names) else names[idx - 1]
                result['val'] = (uname, pw)
                user32.DestroyWindow(hwnd)
                return 0
            if cid in (CID_LOGIN_CANCEL, 2):
                result['val'] = None
                user32.DestroyWindow(hwnd)
                return 0
        if message == WM_KEYDOWN and wparam == VK_ESCAPE:
            result['val'] = None
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY and STATE.get('hwnd'):
            user32.PostMessageW(STATE['hwnd'], WM_INPUT_DONE, 0, 0)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    WC.lpfnWndProc = proc
    B_STYLE[CID_LOGIN_OK] = 'primary'
    B_STYLE[CID_LOGIN_CANCEL] = 'default'
    user32.RegisterClassExW(ctypes.byref(WC))
    x = (user32.GetSystemMetrics(0) - W) // 2
    y = (user32.GetSystemMetrics(1) - 240) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, '登录手机互传',
                                  WS_OVERLAPPEDWINDOW, x, y, W, 240, owner, None, WC.hInstance, None)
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
    return result['val']


def login_flow(owner):
    while True:
        res = login_dialog(owner)
        if not res:
            return False
        uname, pw = res
        if do_login(uname, pw):
            refresh_who()
            return True
        msgbox('登录失败：%s' % ('账号或密码不正确，或尝试次数过多' if uname else '口令不正确或尝试次数过多'),
               TITLE, MB_OK | MB_ICONWARNING, owner)
        if not pw:
            return False


def do_setup(pw):
    ok, obj, _ = post('/api/setup', **{'pass': pw})
    if not ok or not obj.get('ok'):
        show_error('首次设置失败', obj)
        return False
    for c in JAR:
        if c.name == 'psauth':
            save_cookie_value(c.value)
    return True


def setup_flow(owner):
    msgbox('首次使用：请先设置管理员密码。之后可用它进入后台、创建账号并分配权限。',
           TITLE, MB_OK | MB_ICONINFORMATION, owner)
    while True:
        pw = input_box(owner, '首次设置', '请输入管理员密码（至少 8 位）：', '', password=True)
        if pw is None:
            return False
        if len(pw.strip()) < 8:
            msgbox('管理员密码至少 8 位', TITLE, MB_OK | MB_ICONWARNING, owner)
            continue
        pw2 = input_box(owner, '首次设置', '请再输入一次管理员密码：', '', password=True)
        if pw2 is None:
            return False
        if pw2 != pw:
            msgbox('两次输入的密码不一致', TITLE, MB_OK | MB_ICONWARNING, owner)
            continue
        if do_setup(pw.strip()):
            refresh_who()
            return True


def check_auth(owner):
    ok_setup, setup, _ = api('GET', '/api/setup_status')
    if ok_setup and setup.get('needs_setup'):
        return setup_flow(owner)
    token = load_saved_cookie()
    if token and not any(c.name == 'psauth' for c in JAR):
        JAR.set_cookie(http.cookiejar.Cookie(
            version=0, name='psauth', value=token, port=None, port_specified=False,
            domain='127.0.0.1', domain_specified=True, domain_initial_dot=False,
            path='/', path_specified=True, secure=False, expires=None,
            discard=True, comment=None, comment_url=None, rest={}, rfc2109=False))
    ok, obj, _ = api('GET', '/api/settings')
    if ok and obj.get('ok'):
        refresh_who()
        return True
    ok2, obj2, _ = api('GET', '/api/list?path=')
    if ok2 and obj2.get('ok'):
        refresh_who()
        return True
    if login_flow(owner):
        return True
    return False


def user_menu():
    """侧边栏登录人选择：列出管理员与各访问账号，点选后切换登录身份。"""
    names = fetch_account_names()
    cur = STATE.get('who') or '管理员'
    items = []
    for key, label in [('管理员', '管理员（主账号）')] + [(n, n + '（访问账号）') for n in names]:
        tick = '✓ ' if key == cur else '   '
        items.append((tick + label, lambda n=key: switch_login(n), 'normal'))
    items.append(('sep', None, 'sep'))
    items.append(('新建访问账号…', lambda: open_account_create(), 'normal'))
    items.append(('管理访问账号…', lambda: switch_view('devices'), 'normal'))
    open_popup_menu(STATE['hwnd'], items)


def open_account_create():
    """从登录人菜单直接新建访问账号：先切到后台设置再弹出新建框。"""
    switch_view('devices')
    admin_account_add()


def switch_login(name):
    """切换到另一个登录身份：打开登录框（预选身份），成功后按新身份刷新当前视图。"""
    res = login_dialog(STATE['hwnd'], preset=name)
    if not res:
        return
    uname, pw = res
    if do_login(uname, pw):
        refresh_who()
        log_status('登录身份已切换为：%s' % (STATE.get('who') or '管理员'))
        switch_view(STATE['view'])
    else:
        msgbox('切换登录身份失败：账号或密码不正确', TITLE, MB_OK | MB_ICONWARNING)


def close_dialog(owner):
    """关闭主窗口时的三选一：返回 'background' / 'exit' / None（取消）。"""
    result = {'act': None}
    W, CW = 500, 484
    hgt = 286
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = CARD_BRUSH
    WC.lpszClassName = 'PhoneShareCloseDlg_' + uuid.uuid4().hex[:8]
    B_STYLE[1301] = 'primary'
    B_STYLE[1302] = 'danger'
    B_STYLE[1303] = 'default'

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            tx = ('要让手机互传继续在后台工作，还是彻底退出？\r\n\r\n'
                  '· 最小化到托盘：窗口隐藏，托盘与共享服务继续工作；双击桌面图标可再次打开\r\n'
                  '· 退出整个程序：关闭窗口并结束托盘，共享服务一并停止')
            pr = make_ctrl('Static', tx, SS_LEFT, 18, 16, CW - 36, 120, hwnd, 0)
            if FONT:
                user32.SendMessageW(pr, WM_SETFONT, FONT, 1)
            bw, gap = 148, 10
            x0 = (CW - (bw * 2 + gap + 88)) // 2
            make_ctrl('Button', '最小化到托盘', BS_OWNERDRAW | WS_TABSTOP, x0, 190, bw, 38, hwnd, 1301)
            make_ctrl('Button', '退出整个程序', BS_OWNERDRAW | WS_TABSTOP, x0 + bw + gap, 190, bw, 38, hwnd, 1302)
            make_ctrl('Button', '取消', BS_OWNERDRAW | WS_TABSTOP, x0 + bw * 2 + gap * 2, 190, 88, 38, hwnd, 1303)
            return 0
        if message == SP_DRAWITEM:
            try:
                dis = ctypes.cast(lparam, ctypes.POINTER(DRAWITEMSTRUCT)).contents
                if dis.CtlType == ODT_BUTTON:
                    draw_button(dis)
            except Exception:
                pass
            return 1
        if message == SP_CTLCOLORSTATIC:
            gdi32.SetTextColor(wparam, COL_TXT)
            gdi32.SetBkColor(wparam, COL_CARD)
            return CARD_BRUSH
        if message == WM_ERASEBKGND:
            rc = RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rc))
            user32.FillRect(wparam, ctypes.byref(rc), CARD_BRUSH)
            return 1
        if message == WM_COMMAND:
            cid = wparam & 0xFFFF
            if cid in (1301, 1302):
                result['act'] = 'background' if cid == 1301 else 'exit'
                user32.DestroyWindow(hwnd)
                return 0
            if cid in (1303, 2):
                result['act'] = None
                user32.DestroyWindow(hwnd)
                return 0
        if message == WM_KEYDOWN and wparam == VK_ESCAPE:
            result['act'] = None
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY and STATE.get('hwnd'):
            user32.PostMessageW(STATE['hwnd'], WM_INPUT_DONE, 0, 0)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    WC.lpfnWndProc = proc
    user32.RegisterClassExW(ctypes.byref(WC))
    x = (user32.GetSystemMetrics(0) - W) // 2
    y = (user32.GetSystemMetrics(1) - hgt) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, '关闭手机互传',
                                  WS_OVERLAPPEDWINDOW, x, y, W, hgt, owner, None, WC.hInstance, None)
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
    return result['act']


def handle_close(hwnd):
    """主窗口关闭按钮：按偏好（每次询问/后台运行/退出程序）处理。"""
    act = PREFS.get('close_action') or 'ask'
    if act == 'ask':
        act = close_dialog(hwnd)
        if not act:
            return
    if act == 'background':
        user32.ShowWindow(hwnd, SW_HIDE)
        log_status('已最小化到托盘后台运行')
        return
    try:
        os.makedirs(CFG_DIR, exist_ok=True)
        with open(QUIT_FILE, 'w', encoding='utf-8') as f:
            f.write(str(time.time()))
    except OSError:
        pass
    user32.DestroyWindow(hwnd)


# ---------- 通用输入窗口 ----------
def input_box(owner, title, prompt, default='', password=False):
    """通用输入对话框：按提示文字行数计算窗口高度，按钮不再被底边裁切。"""
    result = {'value': None}
    est_lines = 0
    for seg in str(prompt).split('\n'):
        width = sum(15 if ord(ch) > 127 else 8 for ch in seg)
        est_lines += max(1, (width + 372) // 373)
    prompt_h = max(24, est_lines * 22 + 6)
    W = 460
    CW = W - 16                       # 客户区宽度（去掉左右边框）
    pad = 18
    edit_y = 16 + prompt_h + 12
    btn_y = edit_y + 30 + 18
    client_h = btn_y + 36 + 16
    hgt = client_h + 42               # 标题栏与下边框
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = CARD_BRUSH
    WC.lpszClassName = 'PhoneShareInputDlg_' + uuid.uuid4().hex[:8]

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            pr = make_ctrl('Static', prompt, SS_LEFT, pad, 14, CW - pad * 2, prompt_h, hwnd, 0)
            if FONT:
                user32.SendMessageW(pr, WM_SETFONT, FONT, 1)
            style = ES_AUTOHSCROLL | (ES_PASSWORD if password else 0)
            ed = make_ctrl('Edit', default, WS_BORDER | WS_TABSTOP | style,
                           pad, edit_y, CW - pad * 2, 30, hwnd, CID_INPUT_EDIT)
            bw = 96
            make_ctrl('Button', '确定', BS_OWNERDRAW | WS_TABSTOP,
                      CW - pad - bw * 2 - 10, btn_y, bw, 36, hwnd, CID_INPUT_OK)
            make_ctrl('Button', '取消', BS_OWNERDRAW | WS_TABSTOP,
                      CW - pad - bw, btn_y, bw, 36, hwnd, CID_INPUT_CANCEL)
            if FONT:
                user32.SendMessageW(ed, WM_SETFONT, FONT, 1)
            user32.SetFocus(ed)
            return 0
        if message == SP_DRAWITEM:
            try:
                dis = ctypes.cast(lparam, ctypes.POINTER(DRAWITEMSTRUCT)).contents
                if dis.CtlType == ODT_BUTTON:
                    draw_button(dis)
            except Exception:
                pass
            return 1
        if message == SP_CTLCOLORSTATIC:
            gdi32.SetTextColor(wparam, COL_TXT)
            gdi32.SetBkColor(wparam, COL_CARD)
            return CARD_BRUSH
        if message == WM_ERASEBKGND:
            rc = RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rc))
            user32.FillRect(wparam, ctypes.byref(rc), CARD_BRUSH)
            return 1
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
        if message == WM_KEYDOWN and wparam == VK_ESCAPE:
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
    x = (user32.GetSystemMetrics(0) - W) // 2
    y = (user32.GetSystemMetrics(1) - hgt) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, title,
                                  WS_OVERLAPPEDWINDOW, x, y, W, hgt, owner, None, WC.hInstance, None)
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


def account_custom_dialog(owner, title, tip, name_default='', pw_default=''):
    """自定义账号表单：一次输入账号名与登录密码；取消返回 None。"""
    result = {'value': None}
    est_lines = 0
    for seg in str(tip).split('\n'):
        width = sum(15 if ord(ch) > 127 else 8 for ch in seg)
        est_lines += max(1, (width + 372) // 373)
    tip_h = max(24, est_lines * 22 + 6)
    W = 480
    CW = W - 16
    pad = 18
    row1_y = 16 + tip_h + 8
    row2_y = row1_y + 24 + 30 + 14
    btn_y = row2_y + 24 + 30 + 18
    client_h = btn_y + 36 + 16
    hgt = client_h + 42
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = CARD_BRUSH
    WC.lpszClassName = 'PhoneShareAccDlg_' + uuid.uuid4().hex[:8]

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            tp = make_ctrl('Static', tip, SS_LEFT, pad, 14, CW - pad * 2, tip_h, hwnd, 0)
            l1 = make_ctrl('Static', '账号名（2-20 字符，不含空格）', SS_LEFT,
                           pad, row1_y, CW - pad * 2, 22, hwnd, 0)
            e1 = make_ctrl('Edit', name_default, WS_BORDER | WS_TABSTOP | ES_AUTOHSCROLL,
                           pad, row1_y + 24, CW - pad * 2, 30, hwnd, CID_INPUT_EDIT)
            l2 = make_ctrl('Static', '登录密码（至少 6 位；留空表示不修改密码）', SS_LEFT,
                           pad, row2_y, CW - pad * 2, 22, hwnd, 0)
            e2 = make_ctrl('Edit', pw_default,
                           WS_BORDER | WS_TABSTOP | ES_AUTOHSCROLL | ES_PASSWORD,
                           pad, row2_y + 24, CW - pad * 2, 30, hwnd, CID_INPUT_EDIT + 1)
            bw = 96
            make_ctrl('Button', '确定', BS_OWNERDRAW | WS_TABSTOP,
                      CW - pad - bw * 2 - 10, btn_y, bw, 36, hwnd, CID_INPUT_OK)
            make_ctrl('Button', '取消', BS_OWNERDRAW | WS_TABSTOP,
                      CW - pad - bw, btn_y, bw, 36, hwnd, CID_INPUT_CANCEL)
            if FONT:
                for c in (tp, l1, l2, e1, e2):
                    user32.SendMessageW(c, WM_SETFONT, FONT, 1)
            user32.SetFocus(e1)
            return 0
        if message == SP_DRAWITEM:
            try:
                dis = ctypes.cast(lparam, ctypes.POINTER(DRAWITEMSTRUCT)).contents
                if dis.CtlType == ODT_BUTTON:
                    draw_button(dis)
            except Exception:
                pass
            return 1
        if message == SP_CTLCOLORSTATIC:
            gdi32.SetTextColor(wparam, COL_TXT)
            gdi32.SetBkColor(wparam, COL_CARD)
            return CARD_BRUSH
        if message == WM_ERASEBKGND:
            rc = RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rc))
            user32.FillRect(wparam, ctypes.byref(rc), CARD_BRUSH)
            return 1
        if message == WM_COMMAND:
            cid = wparam & 0xFFFF
            if cid == CID_INPUT_OK:
                result['value'] = {'name': get_text(hwnd, CID_INPUT_EDIT).strip(),
                                   'pass': get_text(hwnd, CID_INPUT_EDIT + 1).strip()}
                user32.DestroyWindow(hwnd)
                return 0
            if cid in (CID_INPUT_CANCEL, 2):
                result['value'] = None
                user32.DestroyWindow(hwnd)
                return 0
        if message == WM_KEYDOWN and wparam == VK_ESCAPE:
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
    x = (user32.GetSystemMetrics(0) - W) // 2
    y = (user32.GetSystemMetrics(1) - hgt) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, title,
                                  WS_OVERLAPPEDWINDOW, x, y, W, hgt, owner, None, WC.hInstance, None)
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


def pick_files(owner, filter_str=None):
    buf = ctypes.create_unicode_buffer(32768)
    ofn = OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(OPENFILENAMEW)
    ofn.hwndOwner = owner
    ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
    ofn.nMaxFile = 32768
    ofn.lpstrFilter = filter_str or '所有文件\0*.*\0'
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
    ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
    ofn.nMaxFile = 1024
    ofn.lpstrDefExt = ''
    ofn.Flags = OFN_HIDEREADONLY | OFN_OVERWRITEPROMPT
    return buf.value if comdlg32.GetSaveFileNameW(ctypes.byref(ofn)) else ''


def pick_dir(owner, title='选择保存位置'):
    name_buf = ctypes.create_unicode_buffer(260)
    bi = BROWSEINFOW()
    bi.hwndOwner = owner
    bi.pszDisplayName = ctypes.cast(name_buf, wintypes.LPWSTR)
    bi.lpszTitle = title
    bi.ulFlags = BIF_RETURNONLYFSDIRS
    pidl = shell32.SHBrowseForFolderW(ctypes.byref(bi))
    if not pidl:
        return ''
    buf = ctypes.create_unicode_buffer(1024)
    ok = shell32.SHGetPathFromIDListW(pidl, ctypes.cast(buf, wintypes.LPWSTR))
    ole32.CoTaskMemFree(pidl)
    return buf.value if ok else ''


# ---------- 列表控件工具 ----------
def lv_send(lv, msg, wparam=0, lparam=0):
    return user32.SendMessageW(lv, msg, wparam, lparam)


def make_lv(parent, cid, cols):
    # 不加 LVS_SINGLESEL：支持 Ctrl / Shift 多选，供批量删除、批量下载使用
    lv = make_ctrl('SysListView32', '', LVS_REPORT | LVS_SHOWSELALWAYS |
                   WS_BORDER | WS_TABSTOP | WS_VSCROLL, 0, 0, 400, 200, parent, cid)
    if FONT:
        user32.SendMessageW(lv, WM_SETFONT, FONT, 1)
    lv_send(lv, LVM_SETUNICODEFORMAT, 1, 0)
    lv_send(lv, LVM_SETBKCOLOR, 0, COL_CARD)
    lv_send(lv, LVM_SETTEXTBKCOLOR, 0, COL_CARD)
    lv_send(lv, LVM_SETTEXTCOLOR, 0, COL_TXT)
    ex = LVS_EX_FULLROWSELECT | LVS_EX_DOUBLEBUFFER      # 去掉网格线，靠隔行浅色区分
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


def lv_selected_all(lv, items):
    """按列表顺序返回全部选中项（Ctrl/Shift 多选）。"""
    out = []
    idx = -1
    while True:
        idx = lv_send(lv, LVM_GETNEXTITEM, idx, LVNI_SELECTED)
        if idx < 0 or idx >= len(items):
            break
        out.append(items[idx])
    return out


def select_all_list():
    """把当前文件列表全部条目标记为选中。"""
    n = len(STATE['entries'])
    if STATE.get('grid'):
        GRID['sel'] = set(range(n))
        if n:
            user32.SetFocus(STATE['grid'])
        user32.InvalidateRect(STATE['grid'], None, False)
        update_file_toolbar()
        log_status('已全选 %d 项' % n)
        return
    lv = user32.GetDlgItem(STATE['hwnd'], CID_LIST)
    it = LVITEMW()
    it.mask = LVIF_STATE
    it.stateMask = LVIS_SELECTED
    it.state = LVIS_SELECTED
    for i in range(n):
        it.iItem = i
        lv_send(lv, LVM_SETITEMSTATE, i, ctypes.byref(it))
    if n:
        user32.SetFocus(lv)
    log_status('已全选 %d 项' % n)


# ---------- 文件磁贴网格（仿网页端图标视图） ----------
GRID = {'sel': set(), 'anchor': -1, 'hover': -1, 'scroll': 0, 'rects': [],
        'cols': 1, 'content_h': 0, 'bmps': {}, 'files': {}, 'gen': 0, 'tracking': False}
GRID_TILE_W = 150
GRID_TILE_H = 172
GRID_GAP = 10
GRID_PAD = 12
GRID_THUMB_H = 94


def kind_of(name):
    ext = os.path.splitext(name)[1].lower().lstrip('.')
    if ext in ('mp4', 'mov', 'mkv', 'webm', 'avi', 'm4v', '3gp', 'ts', 'flv', 'wmv'):
        return 'vid'
    if ext in ('mp3', 'flac', 'wav', 'aac', 'm4a', 'ogg', 'opus', 'ape', 'wma'):
        return 'aud'
    if ext in ('zip', 'rar', '7z', 'apk', 'gz', 'bz2', 'xz', 'zst', 'exe', 'msi', 'dmg'):
        return 'zip'
    if ext in ('jpg', 'jpeg', 'png', 'gif', 'webp', 'bmp', 'heic', 'heif', 'svg'):
        return 'img'
    if ext in ('pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'md', 'lrc',
               'html', 'css', 'js', 'json', 'py', 'ini'):
        return 'doc'
    return 'other'


def ext_label(name):
    i = name.rfind('.')
    x = name[i + 1:].upper() if i > 0 else ''
    return (x or 'FILE')[:4]


BADGE_COLORS = {
    'doc': (rgb(233, 239, 255), rgb(53, 104, 240)),
    'img': (rgb(232, 246, 238), rgb(30, 158, 90)),
    'vid': (rgb(240, 234, 255), rgb(107, 70, 229)),
    'aud': (rgb(255, 241, 227), rgb(217, 130, 43)),
    'zip': (rgb(253, 238, 238), rgb(221, 71, 71)),
    'other': (rgb(240, 242, 247), rgb(121, 131, 154)),
}


def date_short(ts):
    try:
        t = time.localtime(int(ts))
        n = time.localtime()
        return time.strftime('%m-%d', t) if t.tm_year == n.tm_year else time.strftime('%Y-%m-%d', t)
    except (ValueError, TypeError, OSError):
        return ''


def grid_free_assets():
    for item in list(GRID['bmps'].values()):
        try:
            gdiplus.GdipDisposeImage(ctypes.c_void_p(item[0]))
        except Exception:
            pass
    GRID['bmps'].clear()
    for pf in list(GRID['files'].values()):
        try:
            os.remove(pf)
        except OSError:
            pass
    GRID['files'].clear()


def grid_prefetch_thumbs(hwnd, entries, gen):
    def work():
        for e in entries:
            if GRID['gen'] != gen:
                return
            if e.get('type') != 'file' or not e.get('image'):
                continue
            rel = e.get('path') or e.get('name') or ''
            if not rel or rel in GRID['files'] or rel in GRID['bmps']:
                continue
            ok, body, _ = api('GET', '/thumb?path=%s&s=240' % q(rel), binary=True, timeout=20)
            if GRID['gen'] != gen:
                return
            if not ok or not isinstance(body, (bytes, bytearray)) or len(body) < 64:
                # 服务端缩略图不可用时，回退下载原图（限制体积与数量），本地由 GDI+ 缩小
                try:
                    fsize = int(e.get('size') or 0)
                except (TypeError, ValueError):
                    fsize = 0
                if fsize > 12 * 1024 * 1024 or len(GRID['files']) >= 80:
                    continue
                ok, body, _ = api('GET', '/file?path=' + q(rel), binary=True, timeout=30)
                if GRID['gen'] != gen:
                    return
                if not ok or not isinstance(body, (bytes, bytearray)) or not body:
                    continue
            tmpdir = cache_dir()
            try:
                os.makedirs(tmpdir, exist_ok=True)
                tmp = os.path.join(tmpdir, 'gt_%d_%d_%d.bin' % (os.getpid(), gen, len(GRID['files'])))
                with open(tmp, 'wb') as f:
                    f.write(body)
            except OSError:
                continue
            GRID['files'][rel] = tmp
            try:
                user32.InvalidateRect(hwnd, None, False)
            except Exception:
                pass

    threading.Thread(target=work, daemon=True).start()


def grid_compute(cw):
    entries = STATE['entries']
    n = len(entries)
    usable = max(1, cw - GRID_PAD * 2)
    cols = max(1, (usable + GRID_GAP) // (GRID_TILE_W + GRID_GAP))
    rects = []
    for i in range(n):
        col, row = i % cols, i // cols
        x = GRID_PAD + col * (GRID_TILE_W + GRID_GAP)
        y = GRID_PAD + row * (GRID_TILE_H + GRID_GAP)
        rects.append((x, y, x + GRID_TILE_W, y + GRID_TILE_H))
    rows = (n + cols - 1) // cols if n else 0
    content_h = GRID_PAD * 2 + rows * (GRID_TILE_H + GRID_GAP) - (GRID_GAP if rows else 0)
    GRID['cols'] = cols
    GRID['rects'] = rects
    GRID['content_h'] = max(0, content_h)
    return rects, GRID['content_h']


def grid_sync_scroll(hwnd, cw=None):
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    cw = rc.right if cw is None else cw
    page = max(1, rc.bottom - rc.top)
    rects, content_h = grid_compute(cw)
    max_scroll = max(0, content_h - page)
    GRID['scroll'] = max(0, min(max_scroll, GRID['scroll']))
    si = SCROLLINFO()
    si.cbSize = ctypes.sizeof(SCROLLINFO)
    si.fMask = SIF_RANGE | SIF_PAGE | SIF_POS
    si.nMin = 0
    si.nMax = max(0, content_h - 1)
    si.nPage = page
    si.nPos = GRID['scroll']
    user32.SetScrollInfo(hwnd, SB_VERT, ctypes.byref(si), True)


def grid_reset():
    GRID['gen'] += 1
    grid_free_assets()
    GRID['sel'] = set()
    GRID['anchor'] = -1
    GRID['hover'] = -1
    GRID['scroll'] = 0
    hwnd = STATE.get('grid')
    if not hwnd:
        return
    grid_sync_scroll(hwnd)
    user32.InvalidateRect(hwnd, None, True)
    grid_prefetch_thumbs(hwnd, list(STATE['entries']), GRID['gen'])


def grid_hit(hwnd, x, y):
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    rects, _ = grid_compute(rc.right)
    y2 = y + GRID['scroll']
    for i, (l, t, r, b) in enumerate(rects):
        if l <= x < r and t <= y2 < b:
            return i
    return -1


def grid_more_hit(hwnd, x, y):
    """是否落在磁贴右上角的「···」按钮上。"""
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    rects, _ = grid_compute(rc.right)
    yy = y + GRID['scroll']
    for i, (l, t, r, b) in enumerate(rects):
        if t <= yy < b and (r - 36) <= x < (r - 8) and (t + 8) <= yy < (t + 28):
            return i
    return -1


def draw_folder_icon(hdc, x, y, g=None):
    """文件夹图标：GDI+ 抗锯齿双色（深色背片 + 主色前片 + 顶部高光）。"""
    own = g is None
    if own:
        g = gp_open(hdc)
    if not g:
        return
    gp_round_rect(g, x + 2, y + 3, 27, 20, 5.5, argb(COL_ACCENT_DK))
    gp_round_rect(g, x + 2, y + 8, 54, 36, 7.5, argb(COL_ACCENT))
    pen = gp_pen(argb(0xFFFFFF, 88), 1.6)
    gp_line(g, pen, x + 8.5, y + 13.0, x + 49.5, y + 13.0)
    gdiplus.GdipDeletePen(pen)
    if own:
        gdiplus.GdipDeleteGraphics(g)


def draw_ext_badge(hdc, tx, ty, tw, th, name, g=None):
    k = kind_of(name)
    bg, fg = BADGE_COLORS.get(k, BADGE_COLORS['other'])
    bx = tx + max(0, (tw - 66) // 2)
    by = ty + max(0, (th - 66) // 2)
    own = g is None
    if own:
        g = gp_open(hdc)
    if g:
        gp_round_rect(g, bx, by, 66, 66, 18, argb(bg),
                      argb(blend_col(fg, 0xFFFFFF, 0.76)), 1.3)
        if own:
            gdiplus.GdipDeleteGraphics(g)
    gdi32.SetBkMode(hdc, TRANSPARENT)
    gdi32.SetTextColor(hdc, fg)
    of = gdi32.SelectObject(hdc, FONT_EXT)
    rc = RECT(bx, by, bx + 66, by + 66)
    user32.DrawTextW(hdc, ext_label(name), -1, ctypes.byref(rc),
                     DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
    gdi32.SelectObject(hdc, of)


def grid_paint(hwnd):
    ps = PAINTSTRUCT()
    hdc0 = user32.BeginPaint(hwnd, ctypes.byref(ps))
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    cw, ch = max(1, rc.right), max(1, rc.bottom)
    # 双缓冲：全部画到内存位图里再一次性拷贝，避免鼠标移动时逐帧闪烁
    mem = gdi32.CreateCompatibleDC(hdc0)
    bmp = gdi32.CreateCompatibleBitmap(hdc0, cw, ch)
    old_bmp = gdi32.SelectObject(mem, bmp)
    hdc = mem
    g = gp_open(hdc)
    _fill_rect(hdc, 0, 0, cw, ch, CARD_BRUSH)
    rects, _ = grid_compute(cw)
    scroll = GRID['scroll']
    gdi32.SetBkMode(hdc, TRANSPARENT)
    entries = STATE['entries']
    if not entries:
        gdi32.SetTextColor(hdc, COL_SUB)
        of = gdi32.SelectObject(hdc, FONT)
        er = RECT(0, 0, cw, ch)
        user32.DrawTextW(hdc, '这个文件夹是空的', -1, ctypes.byref(er),
                         DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
        gdi32.SelectObject(hdc, of)
    img_tiles = []
    for i, e in enumerate(entries):
        l, t, r, b = rects[i]
        t -= scroll
        b -= scroll
        if b < 0 or t > ch:
            continue
        selected = i in GRID['sel']
        if selected:
            fill, border, bw = COL_ACCENT2, COL_ACCENT, 2
        elif i == GRID['hover']:
            fill, border, bw = rgb(248, 251, 255), rgb(190, 205, 245), 1
        else:
            fill, border, bw = COL_CARD, COL_LINE, 1
        if g:
            gp_round_rect(g, l, t, r - l, b - t, 13, argb(fill), argb(border), float(bw))
        tx, ty, tw, th = l + 10, t + 10, (r - l) - 20, GRID_THUMB_H
        if g:
            gp_round_rect(g, tx, ty, tw, th, 13, argb(COL_CARD2),
                          argb(blend_col(COL_LINE, 0xFFFFFF, 0.35)), 1.0)
        name = e.get('name', '')
        if e.get('type') == 'dir':
            draw_folder_icon(hdc, tx + (tw - 58) // 2, ty + (th - 46) // 2, g)
        elif e.get('image'):
            rel = e.get('path') or name
            if rel in GRID['files'] or rel in GRID['bmps']:
                img_tiles.append((rel, tx + 2, ty + 2, tw - 4, th - 4))
            else:
                draw_ext_badge(hdc, tx, ty, tw, th, name, g)
        else:
            draw_ext_badge(hdc, tx, ty, tw, th, name, g)
        gdi32.SetTextColor(hdc, COL_TXT)
        of = gdi32.SelectObject(hdc, FONT)
        nr = RECT(l + 8, t + GRID_THUMB_H + 16, r - 8, t + GRID_THUMB_H + 48)
        user32.DrawTextW(hdc, name, -1, ctypes.byref(nr),
                         DT_CENTER | DT_WORDBREAK | DT_NOPREFIX | 0x00002000)
        if e.get('type') != 'dir':
            sub = ('%s · %s' % (e.get('size_h', ''), date_short(e.get('mtime')))).strip(' ·')
            gdi32.SetTextColor(hdc, COL_SUB)
            gdi32.SelectObject(hdc, FONT_SMALL)
            sr = RECT(l + 8, t + GRID_TILE_H - 26, r - 8, t + GRID_TILE_H - 8)
            user32.DrawTextW(hdc, sub, -1, ctypes.byref(sr),
                             DT_CENTER | DT_SINGLELINE | DT_NOPREFIX)
        gdi32.SelectObject(hdc, of)
        # 右上角「···」操作入口：点击后弹出与右键相同的菜单
        ml, mt2, mr, mb = r - 36, t + 8, r - 8, t + 28
        hot_more = (i == GRID['hover'] or selected)
        draw_pill(hdc, ml, mt2, mr, mb, COL_ACCENT2 if hot_more else COL_CARD2,
                  COL_ACCENT if hot_more else COL_LINE, 12)
        gdi32.SetTextColor(hdc, COL_ACCENT if hot_more else COL_SUB)
        ofm = gdi32.SelectObject(hdc, FONT_BOLD)
        dr = RECT(ml, mt2, mr, mb)
        user32.DrawTextW(hdc, '···', -1, ctypes.byref(dr),
                         DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
        gdi32.SelectObject(hdc, ofm)
        if selected:
            cx, cy = l + 20, t + 20
            brs = gdi32.CreateSolidBrush(COL_ACCENT)
            obs = gdi32.SelectObject(hdc, brs)
            gdi32.Ellipse(hdc, cx - 9, cy - 9, cx + 9, cy + 9)
            gdi32.SelectObject(hdc, obs)
            gdi32.DeleteObject(brs)
            penw = gdi32.CreatePen(0, 2, COL_CARD)
            opp = gdi32.SelectObject(hdc, penw)
            gdi32.MoveToEx(hdc, cx - 4, cy, None)
            gdi32.LineTo(hdc, cx - 1, cy + 3)
            gdi32.LineTo(hdc, cx + 4, cy - 3)
            gdi32.SelectObject(hdc, opp)
            gdi32.DeleteObject(penw)
    if img_tiles and gdip_start():
        gg = PVOID()
        if gdiplus.GdipCreateFromHDC(hdc, ctypes.byref(gg)) == 0:
            gdiplus.GdipSetInterpolationMode(gg, 7)
            for rel, x, y, w, h in img_tiles:
                item = GRID['bmps'].get(rel)
                if not item:
                    tmp = GRID['files'].get(rel, '')
                    if not tmp or not os.path.isfile(tmp):
                        continue
                    pc = PVOID()
                    if gdiplus.GdipCreateBitmapFromFile(tmp, ctypes.byref(pc)) != 0 or not pc:
                        continue
                    tb = PVOID()
                    if gdiplus.GdipGetImageThumbnail(pc, 240, 240, ctypes.byref(tb), None, None) == 0 and tb:
                        gdiplus.GdipDisposeImage(pc)
                        pc = tb
                    iw, ih = UINT(), UINT()
                    gdiplus.GdipGetImageWidth(pc, ctypes.byref(iw))
                    gdiplus.GdipGetImageHeight(pc, ctypes.byref(ih))
                    item = (pc.value, iw.value, ih.value)
                    GRID['bmps'][rel] = item
                pcv, iw, ih = item
                if iw <= 0 or ih <= 0:
                    continue
                sc = min(w / float(iw), h / float(ih))
                dw = max(1, int(iw * sc))
                dh = max(1, int(ih * sc))
                gdiplus.GdipDrawImageRectI(gg, ctypes.c_void_p(pcv),
                                           x + (w - dw) // 2, y + (h - dh) // 2, dw, dh)
            gdiplus.GdipDeleteGraphics(gg)
    if g:
        gdiplus.GdipDeleteGraphics(g)
    db_blit(hdc0, mem, bmp, old_bmp, cw, ch)
    user32.EndPaint(hwnd, ctypes.byref(ps))


def _lp_xy(lparam):
    return ctypes.c_short(lparam & 0xFFFF).value, ctypes.c_short((lparam >> 16) & 0xFFFF).value


def grid_mouse_down(hwnd, lparam):
    x, y = _lp_xy(lparam)
    user32.SetFocus(hwnd)
    idx = grid_hit(hwnd, x, y)
    if idx >= 0 and grid_more_hit(hwnd, x, y) == idx:
        GRID['sel'] = {idx}
        GRID['anchor'] = idx
        user32.InvalidateRect(hwnd, None, False)
        update_file_toolbar()
        try:
            file_context_menu(idx)
        except Exception as ex:
            msgbox('菜单出错：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
        return
    ctrl = bool(user32.GetKeyState(VK_CONTROL) & 0x8000)
    shift = bool(user32.GetKeyState(VK_SHIFT) & 0x8000)
    if idx < 0:
        if not ctrl:
            GRID['sel'].clear()
        GRID['anchor'] = -1
    elif shift and GRID['anchor'] >= 0:
        lo, hi = sorted((GRID['anchor'], idx))
        if not ctrl:
            GRID['sel'].clear()
        GRID['sel'].update(range(lo, hi + 1))
    elif ctrl:
        if idx in GRID['sel']:
            GRID['sel'].discard(idx)
        else:
            GRID['sel'].add(idx)
        GRID['anchor'] = idx
    else:
        GRID['sel'] = {idx}
        GRID['anchor'] = idx
    user32.InvalidateRect(hwnd, None, False)
    update_file_toolbar()


def grid_dblclick(hwnd, lparam):
    x, y = _lp_xy(lparam)
    idx = grid_hit(hwnd, x, y)
    if idx < 0:
        return
    GRID['sel'] = {idx}
    GRID['anchor'] = idx
    user32.InvalidateRect(hwnd, None, False)
    update_file_toolbar()
    do_file_double_click()


@WNDPROC
def grid_proc(hwnd, message, wparam, lparam):
    if message == WM_PAINT:
        try:
            grid_paint(hwnd)
        except Exception as ex:
            log_status('绘制文件网格出错：%s' % ex)
            ps = PAINTSTRUCT()
            hdc = user32.BeginPaint(hwnd, ctypes.byref(ps))
            user32.EndPaint(hwnd, ctypes.byref(ps))
        return 0
    if message == WM_ERASEBKGND:
        return 1          # 双缓冲整幅重绘，跳过系统擦底色以避免鼠标移动时闪烁
    if message == WM_SIZE:
        try:
            grid_sync_scroll(hwnd, ctypes.c_ushort(lparam & 0xFFFF).value)
        except Exception:
            pass
        user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_LBUTTONDOWN:
        grid_mouse_down(hwnd, lparam)
        return 0
    if message == WM_LBUTTONDBLCLK:
        grid_dblclick(hwnd, lparam)
        return 0
    if message == WM_RBUTTONUP:
        try:
            file_context_menu()
        except Exception as ex:
            msgbox('菜单出错：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
        return 0
    if message == WM_MOUSEMOVE:
        x, y = _lp_xy(lparam)
        idx = grid_hit(hwnd, x, y)
        if idx != GRID['hover']:
            GRID['hover'] = idx
            user32.InvalidateRect(hwnd, None, False)
        if not GRID['tracking']:
            tme = TRACKMOUSEEVENT()
            tme.cbSize = ctypes.sizeof(TRACKMOUSEEVENT)
            tme.dwFlags = 0x00000002
            tme.hwndTrack = hwnd
            user32.TrackMouseEvent(ctypes.byref(tme))
            GRID['tracking'] = True
        return 0
    if message == WM_MOUSELEAVE:
        GRID['tracking'] = False
        if GRID['hover'] != -1:
            GRID['hover'] = -1
            user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_MOUSEWHEEL:
        delta = ctypes.c_short((wparam >> 16) & 0xFFFF).value
        rc = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(rc))
        grid_compute(rc.right)
        page = max(1, rc.bottom - rc.top)
        max_scroll = max(0, GRID['content_h'] - page)
        GRID['scroll'] = max(0, min(max_scroll, GRID['scroll'] - int(delta / 120.0 * 90)))
        grid_sync_scroll(hwnd)
        user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_VSCROLL:
        code = wparam & 0xFFFF
        rc = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(rc))
        grid_compute(rc.right)
        page = max(1, rc.bottom - rc.top)
        max_scroll = max(0, GRID['content_h'] - page)
        si = SCROLLINFO()
        si.cbSize = ctypes.sizeof(SCROLLINFO)
        si.fMask = SIF_TRACKPOS
        user32.GetScrollInfo(hwnd, SB_VERT, ctypes.byref(si))
        cur = GRID['scroll']
        if code == SB_LINEUP:
            new = cur - 48
        elif code == SB_LINEDOWN:
            new = cur + 48
        elif code == SB_PAGEUP:
            new = cur - page
        elif code == SB_PAGEDOWN:
            new = cur + page
        elif code in (SB_THUMBTRACK, SB_THUMBPOSITION):
            new = si.nTrackPos
        elif code == SB_TOP:
            new = 0
        elif code == SB_BOTTOM:
            new = max_scroll
        else:
            new = cur
        GRID['scroll'] = max(0, min(max_scroll, new))
        grid_sync_scroll(hwnd)
        user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_KEYDOWN:
        if wparam == VK_RETURN:
            do_file_double_click()
            return 0
        if wparam == 0x41 and (user32.GetKeyState(VK_CONTROL) & 0x8000):
            select_all_list()
            return 0
        if wparam == VK_ESCAPE:
            GRID['sel'].clear()
            user32.InvalidateRect(hwnd, None, False)
            update_file_toolbar()
            return 0
        return 0
    if message == WM_SETFOCUS or message == WM_KILLFOCUS:
        user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_DESTROY:
        grid_free_assets()
        return 0
    return user32.DefWindowProcW(hwnd, message, wparam, lparam)


def make_grid(parent, cid):
    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.style = 0x000B                 # CS_VREDRAW | CS_HREDRAW | CS_DBLCLKS
    wc.hInstance = kernel32.GetModuleHandleW(None)
    wc.lpfnWndProc = grid_proc
    wc.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    wc.hbrBackground = CARD_BRUSH
    wc.lpszClassName = 'PhoneShareFileGrid'
    user32.RegisterClassExW(ctypes.byref(wc))
    return user32.CreateWindowExW(0, 'PhoneShareFileGrid', '',
                                  WS_CHILD | WS_VISIBLE | WS_BORDER | WS_VSCROLL | WS_TABSTOP,
                                  0, 0, 400, 200, parent, cid, wc.hInstance, None)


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
    grid_reset()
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
    grid_reset()
    set_text(STATE['hwnd'], '回收站（保留 %s 天，共 %s）'
             % (obj.get('retain_days', ''), obj.get('total_h', '')), CID_ADDR)
    update_file_toolbar()
    log_status('回收站共 %d 项' % len(rows))


def do_search():
    kw = input_box(STATE['hwnd'], '搜索文件', '输入文件名或内容关键词：')
    if not kw:
        return
    MB_YESNO, MB_DEFN2, IDYES = 0x4, 0x20, 6
    scope = 'content' if msgbox(
        '是否同时搜索文本文件内容？\n选「否」只按文件名搜索（更快）。',
        TITLE, MB_YESNO | MB_ICONQUESTION | MB_DEFN2) == IDYES else 'name'
    ok, obj, _ = api('GET', '/api/search?q=' + q(kw) + '&limit=300&scope=' + scope)
    if not ok or not obj.get('ok'):
        show_error('搜索失败', obj)
        return
    STATE['file_mode'] = 'search'
    STATE['entries'] = list(obj.get('entries', []))
    rows = [(e.get('name', ''), '文件夹' if e.get('type') == 'dir' else '文件',
             '' if e.get('type') == 'dir' else e.get('size_h', ''),
             fmt_time(e.get('mtime')), e.get('path', '')) for e in STATE['entries']]
    grid_reset()
    label = '搜索「%s」%s的结果' % (kw, '（含内容）' if scope == 'content' else '')
    set_text(STATE['hwnd'], label, CID_ADDR)
    update_file_toolbar()
    log_status('%s：%d 条结果' % (label, len(rows)))


def update_file_toolbar():
    """顶部工具栏只保留全局动作；与选中项相关的动作仅在有选中时出现。"""
    rec = STATE['file_mode'] == 'recycle'
    n = len(selected_files()) if STATE.get('grid') else 0
    show_map = [
        (CID_UPLOAD, (not rec) and perm_allows('upload')),
        (CID_MKDIR, not rec),
        (CID_OPEN, (not rec) and n == 1),
        (CID_DOWNLOAD, (not rec) and n >= 1 and perm_allows('download')),
        (CID_ZIP, (not rec) and n >= 1 and perm_allows('download')),
        (CID_RENAME, (not rec) and n == 1),
        (CID_DELETE, (not rec) and n >= 1),
        (CID_RESTORE, rec and n >= 1), (CID_PURGE, rec and n >= 1),
        (CID_ALL, not rec),
        (CID_SEARCH, not rec), (CID_RECYCLE, not rec),
        (CID_REFRESH, True),
    ]
    changed = False
    for cid, show in show_map:
        h = user32.GetDlgItem(STATE['hwnd'], cid)
        if h:
            was = bool(user32.IsWindowVisible(h))
            if was != bool(show):
                user32.ShowWindow(h, SW_SHOW if show else SW_HIDE)
                changed = True
    upbar = user32.GetDlgItem(STATE['hwnd'], CID_UPBAR)
    if upbar:
        show_up = not rec
        if bool(user32.IsWindowVisible(upbar)) != show_up:
            user32.ShowWindow(upbar, SW_SHOW if show_up else SW_HIDE)
            changed = True
        user32.EnableWindow(upbar, bool(show_up and STATE.get('cur') and STATE['file_mode'] == 'files'))
    if changed and STATE.get('hwnd'):
        relayout(STATE['hwnd'])


def go_up():
    """返回上一级目录；已在根目录时只提示不动作。"""
    if STATE.get('file_mode') == 'recycle':
        return
    cur = STATE.get('cur', '')
    if not cur:
        log_status('已在根目录')
        return
    parent = cur.rsplit('/', 1)[0] if '/' in cur else ''
    load_dir(parent)


def selected_files():
    if STATE.get('grid'):
        es = STATE['entries']
        return [es[i] for i in sorted(GRID['sel']) if 0 <= i < len(es)]
    return lv_selected_all(user32.GetDlgItem(STATE['hwnd'], CID_LIST), STATE['entries'])


def selected_file():
    es = selected_files()
    return es[0] if es else None


def upload_paths(paths, target=None, entries=None):
    """把本地文件逐个上传到服务端目录（默认当前目录），返回 (成功数, 失败数)。

    entries 可传 [(本地路径, 相对子目录)]，用于拖入文件夹时保留目录层级。
    """
    if target is None:
        target = STATE['cur'] if STATE['file_mode'] == 'files' else ''
    if entries is None:
        entries = [(fp, '') for fp in (paths or [])]
    done, fail = 0, 0
    for fp, rel_dir in entries:
        name = os.path.basename(fp)
        sub = (os.path.join(target, rel_dir) if rel_dir else target).replace('\\', '/')
        log_status('上传中：%s' % (rel_dir + '/' + name if rel_dir else name))
        try:
            with open(fp, 'rb') as f:
                data = f.read()
        except OSError as e:
            msgbox('读取文件失败：%s\n%s' % (name, e), TITLE, MB_OK | MB_ICONWARNING)
            fail += 1
            continue
        ok, obj, _ = api('POST', '/api/upload?path=%s&name=%s&mkdir=1' % (q(sub), q(name)),
                         data=data, ctype='application/octet-stream')
        if ok and obj.get('ok'):
            done += 1
        else:
            fail += 1
            show_error('上传失败：%s' % name, obj)
    return done, fail


def do_upload():
    files = pick_files(STATE['hwnd'])
    if not files:
        return
    done, fail = upload_paths(files)
    if STATE['file_mode'] == 'files':
        load_dir(STATE['cur'])
    log_status('上传完成：成功 %d 个，失败 %d 个' % (done, fail))


def fetch_pack(paths):
    """向服务端申请下载：单个文件直下，多个文件自动打成 ZIP。返回 (文件名, 内容) 或 (None, None)。"""
    ok, obj, _ = api('POST', '/api/download',
                     data=json.dumps({'paths': paths}).encode('utf-8'),
                     ctype='application/json', timeout=300)
    if not ok or not obj.get('ok'):
        show_error('准备下载失败', obj)
        return None, None
    url = obj.get('url', '')
    if not url:
        show_error('准备下载失败', {'error': '服务端未返回下载地址'})
        return None, None
    name = obj.get('name') or os.path.basename(paths[0])
    log_status('下载中：%s' % name)
    ok2, body, _ = api('GET', url, binary=True, timeout=600)
    if not ok2:
        show_error('下载失败', {'error': str(body)})
        return None, None
    return name, body


def collect_file_paths(entries):
    """把列表条目展开成可下载的文件相对路径（文件夹递归展开）。"""
    out = []
    for e in entries:
        p = e.get('path') or e.get('name') or ''
        if not p:
            continue
        if e.get('type') != 'dir':
            out.append(p)
            continue
        stack = [p]
        while stack and len(out) < 5000:
            cur = stack.pop()
            ok, obj, _ = api('GET', '/api/list?path=' + q(cur))
            if not ok or not obj.get('ok'):
                continue
            for sub in obj.get('entries', []):
                sp = sub.get('path') or ''
                if not sp:
                    continue
                if sub.get('type') == 'dir':
                    stack.append(sp)
                else:
                    out.append(sp)
    return out


def do_download(open_with=False):
    es = selected_files()
    if not es:
        msgbox('请先选中至少一个文件', TITLE, MB_OK | MB_ICONWARNING)
        return
    if open_with:
        e = es[0]
        name = e.get('name', '')
        if e.get('type') == 'dir':
            msgbox('请先进入文件夹，再打开其中的文件', TITLE, MB_OK | MB_ICONWARNING)
            return
        if os.path.splitext(name)[1].lower() in IMG_NATIVE_EXT:
            open_image_viewer(e)      # 图片走内置查看器，可左右连续浏览
            return
        name, body = fetch_pack([e.get('path') or name])
        if name is None:
            return
        preview = cache_dir()
        os.makedirs(preview, exist_ok=True)
        local = os.path.join(preview, name)
        try:
            with open(local, 'wb') as f:
                f.write(body)
        except OSError as ex:
            msgbox('保存文件失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
            return
        try:
            os.startfile(local)
        except OSError as ex:
            msgbox('无法用系统程序打开：%s\n文件已保存到：%s' % (ex, local),
                   TITLE, MB_OK | MB_ICONWARNING)
        log_status('已用系统程序打开：%s' % name)
        return
    if len(es) == 1 and es[0].get('type') != 'dir':
        e = es[0]
        name, body = fetch_pack([e.get('path') or e.get('name', '')])
        if name is None:
            return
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
        log_status('已保存：%s' % local)
        return
    do_zip(es)      # 多选或选中文件夹：自动打包下载


def do_open_selected():
    """打开当前选中项：目录直接进入，文件交系统程序（图片走内置查看器）。"""
    e = selected_file()
    if e and e.get('type') == 'dir' and STATE['file_mode'] != 'recycle':
        load_dir(e.get('path') or e.get('name', ''))
    else:
        do_download(True)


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
    ok, obj, _ = post('/api/rename', path=p, to=new_name)
    if not ok or not obj.get('ok'):
        show_error('重命名失败', obj)
        return
    load_dir(STATE['cur'])


def do_delete():
    es = selected_files()
    if not es:
        msgbox('请先选中至少一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    names = [e.get('name', '') for e in es]
    shown = '\n'.join(names[:10]) + ('\n……等共 %d 项' % len(names) if len(names) > 10 else '')
    ans = input_box(STATE['hwnd'], '删除确认',
                    '删除会移入回收站。请手打「删除」两个字确认：\n' + shown)
    if ans != '删除':
        return
    done, fails = 0, []
    for e in es:
        rel = e.get('path') or e.get('name', '')
        ok, obj, _ = post('/api/delete', path=rel, confirm='删除')
        if ok and obj.get('ok'):
            done += 1
        else:
            fails.append('%s：%s' % (e.get('name', ''), (obj or {}).get('error', '删除失败')))
    load_dir(STATE['cur'])
    log_status('已移入回收站 %d 项%s' % (done, '，失败 %d 项' % len(fails) if fails else ''))
    if fails:
        msgbox('\n'.join(fails[:10]), TITLE, MB_OK | MB_ICONWARNING)


def do_restore():
    es = selected_files()
    if not es:
        msgbox('请先选中至少一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    done, fails = 0, []
    for e in es:
        ok, obj, _ = post('/api/restore', id=e.get('id', ''))
        if ok and obj.get('ok'):
            done += 1
        else:
            fails.append('%s：%s' % (e.get('name', ''), (obj or {}).get('error', '还原失败')))
    load_deleted()
    log_status('已还原 %d 项%s' % (done, '，失败 %d 项' % len(fails) if fails else ''))
    if fails:
        msgbox('\n'.join(fails[:10]), TITLE, MB_OK | MB_ICONWARNING)


def do_purge():
    es = selected_files()
    if not es:
        msgbox('请先选中至少一项', TITLE, MB_OK | MB_ICONWARNING)
        return
    names = [e.get('name', '') for e in es]
    shown = '\n'.join(names[:10]) + ('\n……等共 %d 项' % len(names) if len(names) > 10 else '')
    ans = input_box(STATE['hwnd'], '彻底删除',
                    '彻底删除后无法恢复。请手打「删除」两个字确认：\n' + shown)
    if ans != '删除':
        return
    done, fails = 0, []
    for e in es:
        ok, obj, _ = post('/api/purge', id=e.get('id', ''), confirm='删除')
        if ok and obj.get('ok'):
            done += 1
        else:
            fails.append('%s：%s' % (e.get('name', ''), (obj or {}).get('error', '彻底删除失败')))
    load_deleted()
    log_status('已彻底删除 %d 项%s' % (done, '，失败 %d 项' % len(fails) if fails else ''))
    if fails:
        msgbox('\n'.join(fails[:10]), TITLE, MB_OK | MB_ICONWARNING)


def do_zip(entries=None):
    """打包下载：选中项优先；未选中则打包当前目录全部内容（文件夹递归展开）。"""
    if entries is None:
        entries = selected_files()
    if not entries:
        entries = list(STATE['entries'])
    if not entries:
        msgbox('当前目录没有可打包的内容', TITLE, MB_OK | MB_ICONWARNING)
        return
    paths = collect_file_paths(entries)
    if not paths:
        msgbox('没有可打包的文件', TITLE, MB_OK | MB_ICONWARNING)
        return
    log_status('正在准备打包 %d 个文件…' % len(paths))
    name, body = fetch_pack(paths)
    if name is None:
        return
    folder = pick_dir(STATE['hwnd'], '选择保存位置')
    if not folder:
        return
    local = os.path.join(folder, os.path.basename(name))
    try:
        with open(local, 'wb') as f:
            f.write(body)
        log_status('已保存：%s' % local)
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


# ---------- 内置图片查看器（GDI+） ----------
VIEWER = {'hwnd': None, 'items': [], 'idx': 0, 'bmp': None, 'w': 0, 'h': 0, 'tmp': ''}


def viewer_release():
    if VIEWER['bmp']:
        try:
            gdiplus.GdipDisposeImage(VIEWER['bmp'])
        except Exception:
            pass
        VIEWER['bmp'] = None
    VIEWER['w'] = VIEWER['h'] = 0
    tmp = VIEWER['tmp']
    VIEWER['tmp'] = ''
    if tmp:
        try:
            os.remove(tmp)
        except OSError:
            pass


def viewer_update_title():
    if not VIEWER['hwnd'] or not VIEWER['items']:
        return
    idx = VIEWER['idx']
    name = VIEWER['items'][idx][1]
    user32.SetWindowTextW(VIEWER['hwnd'], '图片查看 %d/%d — %s（← → 切换，Esc 关闭）'
                          % (idx + 1, len(VIEWER['items']), name))


def viewer_show(idx):
    items = VIEWER['items']
    if not items:
        return
    idx %= len(items)
    VIEWER['idx'] = idx
    rel, name = items[idx]
    owner = VIEWER['hwnd'] or STATE['hwnd']
    ok, body, _ = api('GET', '/file?path=' + q(rel), binary=True)
    if not ok:
        msgbox('读取图片失败：%s' % name, TITLE, MB_OK | MB_ICONWARNING, owner)
        return
    if not gdip_start():
        msgbox('图片显示组件初始化失败', TITLE, MB_OK | MB_ICONERROR, owner)
        return
    tmpdir = cache_dir()
    os.makedirs(tmpdir, exist_ok=True)
    ext = os.path.splitext(name)[1].lower() or '.img'
    tmp = os.path.join(tmpdir, 'view_%d_%d%s' % (os.getpid(), idx, ext))
    try:
        with open(tmp, 'wb') as f:
            f.write(body)
    except OSError as ex:
        msgbox('写入预览缓存失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING, owner)
        return
    pc = PVOID()
    st = gdiplus.GdipCreateBitmapFromFile(tmp, ctypes.byref(pc))
    if st != 0 or not pc:
        try:
            os.remove(tmp)
        except OSError:
            pass
        msgbox('这张图片无法内置预览：%s' % name, TITLE, MB_OK | MB_ICONWARNING, owner)
        return
    viewer_release()
    VIEWER['bmp'] = pc
    VIEWER['tmp'] = tmp
    w, h = UINT(), UINT()
    gdiplus.GdipGetImageWidth(pc, ctypes.byref(w))
    gdiplus.GdipGetImageHeight(pc, ctypes.byref(h))
    VIEWER['w'], VIEWER['h'] = w.value, h.value
    viewer_update_title()
    if VIEWER['hwnd']:
        user32.InvalidateRect(VIEWER['hwnd'], None, True)


def viewer_step(delta):
    if len(VIEWER['items']) > 1:
        viewer_show(VIEWER['idx'] + delta)


@WNDPROC
def viewer_proc(hwnd, message, wparam, lparam):
    if message == WM_SIZE:
        user32.InvalidateRect(hwnd, None, True)
        return 0
    if message == WM_PAINT:
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, ctypes.byref(ps))
        r = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(r))
        cw, ch = r.right - r.left, r.bottom - r.top
        g = PVOID()
        if gdiplus.GdipCreateFromHDC(hdc, ctypes.byref(g)) == 0:
            gdiplus.GdipGraphicsClear(g, 0xFF1E1E1E)
            if VIEWER['bmp'] and VIEWER['w'] > 0 and VIEWER['h'] > 0 and cw > 2 and ch > 2:
                sc = min(cw / float(VIEWER['w']), ch / float(VIEWER['h']))
                dw = max(1, int(VIEWER['w'] * sc))
                dh = max(1, int(VIEWER['h'] * sc))
                gdiplus.GdipSetInterpolationMode(g, 7)      # HighQualityBicubic
                gdiplus.GdipDrawImageRectI(g, VIEWER['bmp'],
                                           (cw - dw) // 2, (ch - dh) // 2, dw, dh)
            gdiplus.GdipDeleteGraphics(g)
        else:
            user32.FillRect(hdc, ctypes.byref(r), BG_BRUSH)
        user32.EndPaint(hwnd, ctypes.byref(ps))
        return 0
    if message == WM_KEYDOWN:
        if wparam == VK_LEFT:
            viewer_step(-1)
            return 0
        if wparam == VK_RIGHT:
            viewer_step(1)
            return 0
        if wparam == VK_ESCAPE:
            user32.DestroyWindow(hwnd)
            return 0
    if message == WM_MOUSEWHEEL:
        d = (wparam >> 16) & 0xFFFF
        viewer_step(-1 if d > 0 else 1)
        return 0
    if message == WM_CLOSE:
        user32.DestroyWindow(hwnd)
        return 0
    if message == WM_DESTROY:
        viewer_release()
        VIEWER['hwnd'] = None
        return 0
    return user32.DefWindowProcW(hwnd, message, wparam, lparam)


def open_image_viewer(entry):
    items = []
    cur = 0
    for e in STATE['entries']:
        if e.get('type') == 'dir':
            continue
        n = e.get('name', '')
        if os.path.splitext(n)[1].lower() in IMG_NATIVE_EXT:
            if e is entry:
                cur = len(items)
            items.append((e.get('path') or n, n))
    if not items:
        return
    if not gdip_start():
        msgbox('图片显示组件初始化失败', TITLE, MB_OK | MB_ICONERROR)
        return
    if not VIEWER['hwnd']:
        wc = WNDCLASSEXW()
        wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
        wc.hInstance = kernel32.GetModuleHandleW(None)
        wc.lpfnWndProc = viewer_proc
        wc.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
        wc.hbrBackground = BG_BRUSH
        wc.lpszClassName = 'PhoneShareImageView'
        wc.hIcon = app_icon_handle()
        wc.hIconSm = wc.hIcon
        user32.RegisterClassExW(ctypes.byref(wc))
        sw, sh = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
        w, h = min(1100, max(560, sw - 240)), min(760, max(420, sh - 200))
        x, y = (sw - w) // 2, (sh - h) // 2
        hv = user32.CreateWindowExW(0, 'PhoneShareImageView', '图片查看',
                                    WS_OVERLAPPEDWINDOW | WS_VISIBLE,
                                    x, y, w, h, STATE['hwnd'], None, wc.hInstance, None)
        if not hv:
            msgbox('创建图片查看窗口失败', TITLE, MB_OK | MB_ICONERROR)
            return
        VIEWER['hwnd'] = hv
        user32.ShowWindow(hv, SW_SHOW)
        user32.SetForegroundWindow(hv)
        user32.SetFocus(hv)
    VIEWER['items'] = items
    viewer_show(cur)


# ---------- 拖拽上传 ----------
_DROP_PROCS = []


def collect_dropped_files(paths):
    """展开拖入的文件与文件夹，返回 ([(本地文件, 相对子目录)], 文件夹数)。"""
    entries, dirs = [], 0
    for p in paths:
        if os.path.isfile(p):
            entries.append((p, ''))
        elif os.path.isdir(p):
            dirs += 1
            root = os.path.dirname(os.path.abspath(p.rstrip('\\/')))
            for dirpath, _dirnames, filenames in os.walk(p):
                rel = os.path.relpath(dirpath, root)
                rel = '' if rel == '.' else rel.replace('\\', '/')
                for fn in filenames:
                    entries.append((os.path.join(dirpath, fn), rel))
    return entries, dirs


def do_drop_files(hdrop):
    count = int(shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0))
    paths = []
    for i in range(count):
        buf = ctypes.create_unicode_buffer(32768)
        shell32.DragQueryFileW(hdrop, i, ctypes.cast(buf, wintypes.LPWSTR), 32768)
        if buf.value:
            paths.append(buf.value)
    shell32.DragFinish(hdrop)
    entries, dirs = collect_dropped_files(paths)
    if not entries:
        return
    done, fail = upload_paths(None, entries=entries)
    if STATE['file_mode'] == 'files':
        load_dir(STATE['cur'])
    extra = '（含 %d 个文件夹）' % dirs if dirs else ''
    log_status('拖拽上传完成：成功 %d 个，失败 %d 个%s' % (done, fail, extra))


def enable_drop(hwnd):
    """让窗口或控件接受拖入的文件；子控件挂子类过程转发 WM_DROPFILES。"""
    if hwnd != STATE['hwnd']:
        holder = {'old': None}

        @WNDPROC
        def proc(h, m, w, l):
            if m == WM_DROPFILES:
                try:
                    do_drop_files(w)
                except Exception as ex:
                    msgbox('拖拽上传出错：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
                return 0
            return user32.CallWindowProcW(holder['old'], h, m, w, l)

        holder['old'] = user32.SetWindowLongPtrW(hwnd, GWLP_WNDPROC,
                                                 ctypes.cast(proc, PVOID))
        _DROP_PROCS.append(proc)
    shell32.DragAcceptFiles(hwnd, True)


def enable_drop_tree(hwnd):
    enable_drop(hwnd)
    children = []

    @ENUMPROC
    def cb(h, l):
        children.append(h)
        return True

    user32.EnumChildWindows(hwnd, cb, 0)
    for ch in children:
        enable_drop(ch)


# ---------- 分享视图 ----------
def load_share():
    ok, sh, _ = api('GET', '/api/share_info')
    ok2, st, _ = api('GET', '/api/settings')
    ok3, smb, _ = api('GET', '/api/smb_status')
    public = sh.get('public', '') if ok and sh.get('ok') else ''
    port = sh.get('port', '') if ok and sh.get('ok') else ''
    lan = '%s://127.0.0.1:%s' % (SCHEME, port) if port else STATE['base']
    has_token = bool(ok2 and st.get('ok') and st.get('has_token'))
    smb_on = bool(ok3 and smb.get('ok') and smb.get('share'))
    acc = smb.get('account_name', '') if ok3 and smb.get('ok') else ''
    STATE['share_public'] = public
    STATE['share_lan'] = lan
    target = share_qr_text()
    rows = [
        {'key': 'public', 'avatar': icon_av('globe'),
         'title': '⚠ 公网访问已开启' if public else '公网地址',
         'body': public or '未开启（请运行桌面上的「启动公网访问」）',
         'desc': ('任何人拿到此地址都能尝试登录，请用强密码；不用时请运行「停止公网访问」'
                  if public else '发给家人朋友时使用；未开启时二维码改用本机地址'),
         'actions': ([('复制', 'primary', 'copy_addr'), ('打开网页版', 'default', 'open_web')]
                     if public else [('复制本机地址', 'default', 'copy_lan')])},
        {'key': 'lan', 'avatar': icon_av('monitor'), 'title': '本机地址',
         'body': lan, 'desc': '仅本机浏览器可访问',
         'actions': [('复制', 'default', 'copy_lan')]},
        {'key': 'token', 'avatar': icon_av('key'), 'title': '管理员口令',
         'body': '已设置' if has_token else '未设置',
         'desc': '修改请使用左侧「后台设置」里的管理员口令一项', 'actions': []},
        {'key': 'smb', 'avatar': icon_av('folder'), 'title': 'SMB 共享',
         'body': ('已开启' if smb_on else '未开启') + ('（账号 %s）' % acc if acc else ''),
         'desc': '在局域网里用资源管理器访问共享目录',
         'actions': [('关闭共享' if smb_on else '开启共享',
                      'danger' if smb_on else 'primary', 'smb_toggle')]},
        {'key': 'qr', 'avatar': icon_av('qr'), 'title': '二维码内容',
         'body': target, 'desc': '右侧二维码即此地址，可保存图片或点「刷新二维码」重建',
         'actions': []},
    ]
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_S_INFO), rows, on_action=share_row_action)
    share_refresh_qr(quiet=True)
    log_status('分享信息已刷新')


def share_row_action(row, key):
    if key == 'copy_addr':
        share_copy_addr()
    elif key == 'copy_lan':
        lan = STATE.get('share_lan') or STATE['base']
        if copy_to_clipboard(lan):
            log_status('已复制本机地址：%s' % lan)
        else:
            msgbox('复制失败，请手动选择：\n%s' % lan, TITLE, MB_OK | MB_ICONWARNING)
    elif key == 'open_web':
        try:
            os.startfile(STATE['base'] + '/')
        except OSError as ex:
            msgbox('打开网页版失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
    elif key == 'gen_pwd':
        share_generate_pwd()
    elif key == 'pwd_help':
        share_copy_pwd()
    elif key == 'smb_toggle':
        share_smb_toggle()


def share_qr_text():
    return STATE.get('share_public') or (STATE.get('share_lan', STATE['base']).rstrip('/') + '/')


def share_refresh_qr(quiet=False):
    """重新生成并显示分享二维码（内容为公网地址，未开启时为局域网地址）。"""
    target = share_qr_text()
    ok, png, _ = api('GET', '/api/qr?quiet=1&text=%s&t=%d' % (q(target), int(time.time() * 1000)),
                     binary=True)
    if not ok or not png or png[:8] != b'\x89PNG\r\n\x1a\n':
        STATE['qr_png'] = b''
        STATE['qr_tmp'] = ''
        ctrl = user32.GetDlgItem(STATE['hwnd'], CID_S_QRIMG)
        if ctrl:
            user32.InvalidateRect(ctrl, None, True)
        if not quiet:
            show_error('二维码生成失败', {'error': '请确认已安装 segno 组件'})
        log_status('二维码生成失败（缺少 segno 组件）')
        return False
    tmpdir = cache_dir()
    os.makedirs(tmpdir, exist_ok=True)
    tmp = os.path.join(tmpdir, 'share_qr_%d.png' % os.getpid())
    try:
        with open(tmp, 'wb') as f:
            f.write(png)
    except OSError as ex:
        log_status('二维码缓存写入失败：%s' % ex)
        return False
    STATE['qr_png'] = png
    STATE['qr_tmp'] = tmp
    STATE['qr_for'] = target
    ctrl = user32.GetDlgItem(STATE['hwnd'], CID_S_QRIMG)
    if ctrl:
        user32.InvalidateRect(ctrl, None, True)
        user32.UpdateWindow(ctrl)
    lbl = user32.GetDlgItem(STATE['hwnd'], CID_S_QRLBL)
    if lbl:
        user32.SetWindowTextW(lbl, '扫码打开分享页')
    return True


def share_refresh_qr_click():
    """按钮「刷新二维码」：先重新读取公网地址，再重新生成，地址变化也能立即反映。"""
    load_share()


def draw_qr(dis):
    hdc = dis.hDC
    r = dis.rcItem
    _fill_rect(hdc, r.left, r.top, r.right, r.bottom, CARD_BRUSH)
    # 浅色描边
    pen = gdi32.CreatePen(0, 1, COL_LINE)
    old = gdi32.SelectObject(hdc, pen)
    ob = gdi32.SelectObject(hdc, gdi32.GetStockObject(5))
    gdi32.Rectangle(hdc, r.left, r.top, r.right, r.bottom)
    gdi32.SelectObject(hdc, old)
    gdi32.SelectObject(hdc, ob)
    gdi32.DeleteObject(pen)
    drawn = False
    tmp = STATE.get('qr_tmp', '')
    if STATE.get('qr_png') and tmp and os.path.isfile(tmp) and gdip_start():
        pc = PVOID()
        if gdiplus.GdipCreateBitmapFromFile(tmp, ctypes.byref(pc)) == 0 and pc:
            w = UINT()
            h = UINT()
            gdiplus.GdipGetImageWidth(pc, ctypes.byref(w))
            gdiplus.GdipGetImageHeight(pc, ctypes.byref(h))
            g = PVOID()
            if w.value > 0 and h.value > 0 and gdiplus.GdipCreateFromHDC(hdc, ctypes.byref(g)) == 0:
                pad = 10
                cw = max(1, r.right - r.left - pad * 2)
                ch = max(1, r.bottom - r.top - pad * 2)
                sc = min(cw / float(w.value), ch / float(h.value))
                dw = max(1, int(w.value * sc))
                dh = max(1, int(h.value * sc))
                gdiplus.GdipGraphicsClear(g, 0xFFFFFFFF)
                gdiplus.GdipSetInterpolationMode(g, 7)
                gdiplus.GdipDrawImageRectI(g, pc, r.left + (r.right - r.left - dw) // 2,
                                           r.top + (r.bottom - r.top - dh) // 2, dw, dh)
                gdiplus.GdipDeleteGraphics(g)
                drawn = True
            gdiplus.GdipDisposeImage(pc)
    if not drawn:
        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, COL_SUB)
        of = gdi32.SelectObject(hdc, FONT_SMALL)
        box = RECT(r.left, r.top, r.right, r.bottom)
        user32.DrawTextW(hdc, '点击「刷新二维码」生成', -1, ctypes.byref(box),
                         DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
        gdi32.SelectObject(hdc, of)


def share_copy_addr():
    target = STATE.get('share_public') or STATE.get('share_lan') or STATE['base']
    if copy_to_clipboard(target):
        log_status('已复制地址：%s' % target)
    else:
        msgbox('复制失败，请手动选择：\n%s' % target, TITLE, MB_OK | MB_ICONWARNING)


def share_save_qr():
    target = share_qr_text()
    png = STATE.get('qr_png') or b''
    if not png or STATE.get('qr_for') != target:
        ok, png, _ = api('GET', '/api/qr?text=' + q(target), binary=True)
        if not ok or not png:
            show_error('生成二维码失败', {'error': '请检查 segno 依赖'})
            return
    if not png:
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
LEVEL_TXT = {'info': '提示', 'ok': '成功', 'warn': '警告', 'err': '错误', 'bad': '错误', 'danger': '危险'}
REQ_STATE = {'pending': '待审批', 'approved': '已允许', 'rejected': '已拒绝'}


def build_notice_rows(notes, reqs):
    """把系统通知与访客删除申请合并成同一时间线（待审批删除申请置顶）。"""
    rows = []
    for it in reqs:
        t = int(it.get('time') or 0)
        rows.append({
            'kind': 'req', 'time': t, 'time_s': fmt_time(t), 'type': '删除申请',
            'text': '%s（%s，设备 %s，IP %s）' % (it.get('name', ''), it.get('type', ''),
                                            it.get('dev', ''), it.get('ip', '')),
            'state': REQ_STATE.get(it.get('state', ''), it.get('state', '')),
            'lv': '', 'src': it,
        })
    for it in notes:
        t = int(it.get('t') or it.get('time') or 0)
        title = str(it.get('title', ''))
        body = str(it.get('body', ''))
        rows.append({
            'kind': 'note', 'time': t, 'time_s': fmt_time(t), 'type': '系统通知',
            'text': title + ('：' if title and body else '') + body,
            'state': LEVEL_TXT.get(it.get('lv', ''), it.get('lv', '') or '提示'),
            'lv': it.get('lv', '') or '', 'src': it,
        })
    rows.sort(key=lambda r: (0 if r['state'] == '待审批' else 1, -(r['time'] or 0)))
    return rows


def notice_badge(row):
    """行尾状态标签：待审批/已允许/已拒绝，系统通知按级别着色。"""
    if row.get('kind') == 'req':
        st = row.get('state', '')
        if st == '待审批':
            return (st, COL_WARN, COL_WARN2)
        if st == '已允许':
            return (st, COL_OK, COL_OK2)
        return (st, COL_DANGER, COL_DANGER2)
    lv = row.get('lv', '')
    if lv == 'ok':
        return ('成功', COL_OK, COL_OK2)
    if lv == 'warn':
        return ('警告', COL_WARN, COL_WARN2)
    if lv in ('err', 'bad', 'danger'):
        return ('错误', COL_DANGER, COL_DANGER2)
    return ('提示', COL_ACCENT, COL_ACCENT2)


def load_notice():
    ok, lg, _ = api('GET', '/api/notify_log')
    ok2, dr, _ = api('GET', '/api/del_req_list')
    STATE['notes'] = list(lg.get('items', [])) if ok and lg.get('ok') else []
    reqs = (list(dr.get('pending', [])) + list(dr.get('recent', []))) if ok2 and dr.get('ok') else []
    STATE['delreq'] = reqs
    STATE['notice_rows'] = build_notice_rows(STATE['notes'], reqs)
    rows = []
    for i, r in enumerate(STATE['notice_rows']):
        is_req = r['kind'] == 'req'
        pending = is_req and r['state'] == '待审批'
        acts = [('允许删除', 'primary', 'approve'), ('拒绝删除', 'danger', 'reject')] if pending else []
        rows.append({
            'key': 'n%d' % i, 'title': r['type'], 'meta': r['time_s'], 'body': r['text'],
            'avatar': icon_av('trash') if is_req else icon_av('bell'),
            'badge': None if pending else notice_badge(r),
            'actions': acts, 'selectable': True, '_row': r,
        })
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_N_LIST), rows,
           on_action=notice_row_action, empty='暂时没有通知或删除申请')
    try:
        post('/api/badge_seen')
    except Exception:
        pass
    pend = sum(1 for r in STATE['notice_rows'] if r['kind'] == 'req' and r['state'] == '待审批')
    log_status('通知 %d 条 · 删除申请 %d 条（待审批 %d 条）' % (len(STATE['notes']), len(reqs), pend))


def notice_row_action(row, key):
    src = row.get('_row', {})
    if src.get('kind') != 'req':
        return
    ok, obj, _ = post('/api/del_req_set', id=src['src'].get('id', ''), action=key)
    if not ok or not obj.get('ok'):
        show_error('审批失败', obj)
        return
    log_status('已%s删除申请' % ('允许' if key == 'approve' else '拒绝'))
    load_notice()


# ---------- 群聊视图 ----------
CHAT_COLORS = [rgb(53, 104, 240), rgb(30, 158, 90), rgb(217, 130, 43), rgb(107, 70, 229),
               rgb(221, 71, 71), rgb(12, 144, 168), rgb(196, 84, 160), rgb(92, 110, 140)]


def chat_color(name):
    s = str(name or '')
    if not s:
        return CHAT_COLORS[0]
    return CHAT_COLORS[sum(ord(c) for c in s) % len(CHAT_COLORS)]


def text_extent(hdc, text, font):
    old = gdi32.SelectObject(hdc, font)
    sz = wintypes.SIZE()
    s = str(text or '')
    gdi32.GetTextExtentPoint32W(hdc, s, len(s), ctypes.byref(sz))
    gdi32.SelectObject(hdc, old)
    return int(sz.cx)


def chat_scope_info(scope=None):
    """返回当前会话的 (名称, 副标题, 专属颜色)，用于标题栏与列表配色。"""
    if scope is None:
        scope = STATE.get('scope', '')
    msgs = STATE.get('chats', [])
    if scope == 'me':
        return ('管理员私密', '仅管理员可见 · %d 条消息'
                % sum(1 for m in msgs if m.get('scope') == 'me'), CHAT_COLORS[5])
    if scope.startswith('g'):
        gid = scope[1:]
        g = next((x for x in STATE.get('groups', []) if x.get('id') == gid), None)
        if g:
            return (g.get('name', '群聊'), '%d/%d 人 · %d 条消息'
                    % (g.get('count', 0), g.get('max', 50),
                       sum(1 for m in msgs if m.get('scope') == scope)),
                    chat_color(g.get('name', '')))
        return ('群聊', '该群已不存在', COL_SUB)
    return ('公开群聊', '所有设备可见 · %d 条消息'
            % sum(1 for m in msgs if m.get('scope', '') == ''), CHAT_COLORS[0])


def chat_convs():
    convs = [{'scope': '', 'name': '公开群聊', 'sub': '所有设备可见'},
             {'scope': 'me', 'name': '管理员私密', 'sub': '仅管理员可见'}]
    for g in STATE.get('groups', []):
        convs.append({'scope': 'g' + g.get('id', ''), 'name': g.get('name', '群聊'),
                      'sub': '成员 %d/%d 人' % (g.get('count', 0), g.get('max', 50))})
    return convs


def load_chat():
    ok, ms, _ = api('GET', '/api/msgs')
    ok2, gr, _ = api('GET', '/api/group_list')
    STATE['chats'] = list(ms.get('msgs', [])) if ok and ms.get('ok') else []
    STATE['groups'] = list(gr.get('groups', [])) if ok2 and gr.get('ok') else []
    convs = chat_convs()
    codes = [c['scope'] for c in convs]
    if STATE.get('scope') not in codes:
        STATE['scope'] = ''
    # 当前会话没有任何消息时，自动切到第一个有消息的会话，避免一进来是空白
    if not any(m.get('scope', '') == STATE['scope'] for m in STATE['chats']):
        for c in convs:
            if any(m.get('scope', '') == c['scope'] for m in STATE['chats']):
                STATE['scope'] = c['scope']
                break
    rows = []
    for c in convs:
        cnt = sum(1 for m in STATE['chats'] if m.get('scope', '') == c['scope'])
        rows.append({'key': c['scope'], 'avatar': (c['name'][:1], chat_color(c['name'])),
                     'title': c['name'], 'body': c['sub'], 'meta': '%d 条' % cnt,
                     'actions': [], 'selectable': True})
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_C_SCOPE), rows,
           on_pick=chat_pick_scope, sel=STATE['scope'])
    update_chat_header()
    render_chat_msgs()
    log_status('消息 %d 条 · 会话 %d 个' % (len(STATE['chats']), len(rows)))


def chat_pick_scope(row):
    STATE['scope'] = row.get('key', '')
    h = user32.GetDlgItem(STATE['hwnd'], CID_C_SCOPE)
    if h:
        st = cl_state(h)
        st['sel'] = STATE['scope']
        user32.InvalidateRect(h, None, False)
    update_chat_header()
    render_chat_msgs()
    name, sub, _c = chat_scope_info()
    log_status('已切换到「%s」· %s' % (name, sub))


def update_chat_header():
    """群操作按钮只在选中具体群时出现；标题栏重绘为当前会话名称与专属颜色。"""
    sc = STATE.get('scope', '')
    is_group = sc.startswith('g')
    for cid, show in [(CID_C_GRPRENAME, is_group), (CID_C_MEMADD, is_group),
                      (CID_C_GRPDEL, is_group), (CID_C_CLEAR, True)]:
        h = user32.GetDlgItem(STATE['hwnd'], cid)
        if h:
            user32.ShowWindow(h, SW_SHOW if show else SW_HIDE)
    h = user32.GetDlgItem(STATE['hwnd'], CID_C_TITLE)
    if h:
        user32.InvalidateRect(h, None, True)
    relayout(STATE['hwnd'])


def render_chat_msgs():
    scope = STATE.get('scope', '')
    rows = []
    for m in STATE['chats']:
        ms = m.get('scope', '')
        if scope == 'me':
            if ms != 'me':
                continue
        elif scope.startswith('g'):
            if ms != scope:
                continue
        elif ms == 'me' or ms.startswith('g'):
            continue
        text = str(m.get('text', '') or '').strip()
        att = m.get('file') or {}
        desc = ''
        if att.get('name'):
            tag = '图片' if att.get('kind') == 'image' else ('视频' if att.get('kind') == 'video' else '附件')
            desc = '[%s] %s' % (tag, att.get('name'))
        if not text and not desc:
            continue
        sender = str(m.get('name', '') or '未知')
        rows.append({'key': 'm%s' % m.get('id', len(rows)),
                     'avatar': (sender[:1], chat_color(sender)),
                     'title': sender, 'meta': fmt_time(m.get('t')), 'body': text,
                     'desc': desc, 'actions': [], 'selectable': False})
    h = user32.GetDlgItem(STATE['hwnd'], CID_C_MSG)
    if h:
        cl_set(h, rows, empty='这个会话还没有消息，在下方输入框发一条吧')
        cl_scroll_to_bottom(h)


def draw_chat_title(dis):
    hdc = dis.hDC
    r = dis.rcItem
    _fill_rect(hdc, r.left, r.top, r.right, r.bottom, CARD_BRUSH)
    name, sub, color = chat_scope_info()
    gdi32.SetBkMode(hdc, TRANSPARENT)
    br = gdi32.CreateSolidBrush(color)
    ob = gdi32.SelectObject(hdc, br)
    gdi32.Ellipse(hdc, r.left + 2, r.top + 10, r.left + 16, r.top + 24)
    gdi32.SelectObject(hdc, ob)
    gdi32.DeleteObject(br)
    gdi32.SetTextColor(hdc, COL_TXT)
    of = gdi32.SelectObject(hdc, FONT_BOLD)
    nw = text_extent(hdc, name, FONT_BOLD)
    user32.DrawTextW(hdc, name, -1,
                     ctypes.byref(RECT(r.left + 22, r.top, r.left + 24 + nw, r.bottom)),
                     DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
    gdi32.SelectObject(hdc, FONT_SMALL)
    gdi32.SetTextColor(hdc, COL_SUB)
    user32.DrawTextW(hdc, sub, -1,
                     ctypes.byref(RECT(r.left + 30 + nw, r.top, r.right, r.bottom)),
                     DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
    gdi32.SelectObject(hdc, of)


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


def chat_send_media():
    """向当前选中的群发送图片或视频：先上传到群文件夹，再发带附件的消息。"""
    scope = STATE.get('scope', '')
    if not scope.startswith('g'):
        msgbox('请先在左侧「会话」里选择一个群，再发送图片或视频', TITLE, MB_OK | MB_ICONWARNING)
        return
    gid = scope[1:]
    grp = next((g for g in STATE['groups'] if g.get('id') == gid), None)
    if not grp or not grp.get('dir'):
        msgbox('群文件夹不存在，请刷新后重试', TITLE, MB_OK | MB_ICONWARNING)
        return
    files = pick_files(STATE['hwnd'],
                       '图片和视频\0*.jpg;*.jpeg;*.png;*.gif;*.bmp;*.webp;*.heic;*.heif;*.tif;*.tiff;'
                       '*.mp4;*.m4v;*.mov;*.mkv;*.webm;*.avi;*.3gp;*.ts;*.flv;*.wmv\0所有文件\0*.*\0')
    if not files:
        return
    gdir = grp.get('dir', '')
    sent = 0
    for fp in files:
        name = os.path.basename(fp)
        ext = os.path.splitext(name)[1].lower()
        kind = 'image' if ext in IMAGE_EXT else ('video' if ext in VIDEO_EXT else '')
        if not kind:
            msgbox('只能发图片和视频：%s' % name, TITLE, MB_OK | MB_ICONWARNING)
            continue
        try:
            with open(fp, 'rb') as f:
                data = f.read()
        except OSError as e:
            msgbox('读取文件失败：%s\n%s' % (name, e), TITLE, MB_OK | MB_ICONWARNING)
            continue
        log_status('上传附件：%s' % name)
        ok, obj, _ = api('POST', '/api/upload?path=%s&name=%s&mkdir=1' % (q(gdir), q(name)),
                         data=data, ctype='application/octet-stream')
        if not ok or not obj.get('ok'):
            show_error('上传失败：%s' % name, obj)
            continue
        att = {'path': obj.get('path') or (gdir.rstrip('/') + '/' + name),
               'name': name, 'kind': kind}
        ok2, obj2, _ = post('/api/msg_send', text='', scope=scope,
                            file=json.dumps(att, ensure_ascii=False))
        if ok2 and obj2.get('ok'):
            sent += 1
        else:
            show_error('发送附件失败：%s' % name, obj2)
    load_chat()
    log_status('已向「%s」发送 %d 个图片/视频附件' % (grp.get('name', ''), sent))


def chat_group_action(action):
    if action == 'add':
        name = input_box(STATE['hwnd'], '新建群聊', '输入群名称：')
        if not name:
            return
        ok, obj, _ = post('/api/group_add', name=name)
    else:
        scope = STATE.get('scope', '')
        grp = next((g for g in STATE.get('groups', [])
                    if scope == 'g' + g.get('id', '')), None) if scope.startswith('g') else None
        if not grp:
            msgbox('请先在左侧「会话」里选择一个群', TITLE, MB_OK | MB_ICONWARNING)
            return
        gid = grp.get('id', '')
        if action == 'rename':
            name = input_box(STATE['hwnd'], '重命名群聊', '输入新群名称：', grp.get('name', ''))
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


# ---------- 账号视图 ----------
PERM_TEXT = {'view': '浏览', 'download': '下载', 'upload': '上传', 'message': '群聊'}


def perms_text(perms):
    return '、'.join(PERM_TEXT.get(x, x) for x in (perms or [])) or '无权限'


# 临时账号有效期选项：天数，0 表示永不过期
TTL_OPTIONS = [(3, '3 天'), (7, '7 天'), (30, '30 天'), (365, '1 年'), (0, '永不过期')]
# 账号口令本地留档：服务端只存哈希，这里记住刚生成的明文，便于「一键复制」发给对方。
# 落盘前用 Windows DPAPI 加密（见 creds_store.py），旧版明文文件读到时自动迁移；
# DPAPI 不可用时不落盘明文，按「本机未留档」处理。
CREDS_FILE = os.path.join(CFG_DIR, '账号口令.json')
try:
    from creds_store import CredsStore as _CredsStore
except ImportError:  # 以包方式导入时
    from desktop.creds_store import CredsStore as _CredsStore


def _creds_store():
    return _CredsStore(CREDS_FILE)


def creds_load():
    return _creds_store().load()


def creds_save(data):
    return _creds_store().save(data)


def creds_remember(acc_id, name, pw):
    """记住刚创建的账号口令，供一键复制使用（DPAPI 加密落盘）。"""
    return _creds_store().remember(acc_id, name, pw)


def creds_forget(acc_id):
    return _creds_store().forget(acc_id)


def ttl_text(days):
    for d, label in TTL_OPTIONS:
        if d == days:
            return label
    return '%d 天' % days


def account_days_left(acc):
    """距离到期的剩余天数；永不过期返回 0。"""
    exp = int(acc.get('expires') or 0)
    if not exp:
        return 0
    left = exp - int(time.time())
    return max(0, (left + 86399) // 86400)


def ttl_desc(a):
    """账号有效期的一句话描述；永不过期返回固定文案。"""
    exp = int(a.get('expires') or 0)
    if not exp:
        return '永不过期'
    if a.get('expired'):
        return '已过期（%s）' % date_short(exp)
    left = int(a.get('days_left') or 0)
    return '剩余 %d 天（%s 到期）' % (left, date_short(exp))


def ttl_menu(aid):
    """在账号行内弹出有效期下拉菜单：3天 / 7天 / 30天 / 1年 / 永不过期。"""
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_accounts()
        acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        return
    cur_exp = int(acc.get('expires') or 0)
    cur_left = account_days_left(acc)
    items = []
    for days, label in TTL_OPTIONS:
        if days == 0:
            on = not cur_exp
        else:
            on = bool(cur_exp) and abs(cur_left - days) <= 1
        items.append((('✓ ' + label) if on else ('   ' + label),
                      lambda d=days: apply_ttl(aid, d), 'normal'))
    open_popup_menu(STATE['hwnd'], items)


def perms_menu(aid):
    """在账号行内弹出权限菜单：勾选/取消浏览、下载、上传、群聊。"""
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_accounts()
        acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        return
    cur = set(acc.get('perms') or [])
    items = []
    for key in ('view', 'download', 'upload', 'message'):
        on = key in cur
        items.append((('✓ ' + PERM_TEXT.get(key, key)) if on else ('   ' + PERM_TEXT.get(key, key)),
                      lambda k=key: toggle_perm(aid, k), 'normal'))
    open_popup_menu(STATE['hwnd'], items)


def toggle_perm(aid, key):
    """勾选/取消某项权限并立即保存。"""
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_accounts()
        acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        return
    cur = set(acc.get('perms') or [])
    if key in cur:
        cur.discard(key)
    else:
        cur.add(key)
    ordered = [k for k in ('view', 'download', 'upload', 'message') if k in cur]
    ok, obj, _ = post('/api/account_set', id=aid, perms=ordered)
    if not ok or not obj.get('ok'):
        show_error('修改权限失败', obj)
        return
    log_status('账号「%s」权限已更新：%s' % (acc.get('name', ''), perms_text(ordered)))
    load_accounts()


def apply_ttl(aid, days):
    """直接设置账号有效期（天；0 = 永不过期）。"""
    ok, obj, _ = post('/api/account_set', id=aid, days=days)
    if not ok or not obj.get('ok'):
        show_error('修改有效期失败', obj)
        return
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    log_status('账号「%s」有效期已设为 %s' % ((acc or {}).get('name', ''), ttl_text(days)))
    load_accounts()




def random_password(n=10):
    """生成临时账号密码：大小写字母加数字，避免易混字符。"""
    pool = 'abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789'
    return ''.join(random.choice(pool) for _ in range(n))


def copy_account_info(aid, name=None):
    """一键复制账号信息：网址 + 账号名 + 密码 + 有效期。"""
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_accounts()
        acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        msgbox('账号不存在', TITLE, MB_OK | MB_ICONWARNING)
        return
    name = acc.get('name', name or '')
    url = STATE.get('share_public') or STATE.get('share_lan') or STATE['base']
    rec = creds_load().get(aid) or {}
    lines = ['网址：%s' % url, '账号：%s' % name]
    if rec.get('pass'):
        lines.append('密码：%s' % rec.get('pass'))
    else:
        lines.append('密码：（本机未留档，如对方已忘请在账号行重设后再复制）')
    lines.append('有效期：%s' % ttl_desc(acc))
    lines.append('权限：%s' % perms_text(acc.get('perms')))
    text = '手机互传\n' + '\n'.join(lines)
    if copy_to_clipboard(text):
        log_status('已复制账号信息：%s（%s）' % (name, ttl_desc(acc)))
    else:
        msgbox('复制失败，请手动记录：\r\n\r\n%s' % text, TITLE, MB_OK | MB_ICONWARNING)


def copy_account_password(aid):
    """一键复制账号当前密码（只复制密码文本，不弹窗）。"""
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_accounts()
        acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    name = (acc or {}).get('name', '')
    pw = (creds_load().get(aid) or {}).get('pass', '')
    if not pw:
        log_status('账号「%s」本机未留档密码，请先点「随机密码」或「改密码」' % name)
        return
    if copy_to_clipboard(pw):
        log_status('已复制账号「%s」的密码' % name)
    else:
        msgbox('复制失败，请手动记录密码：%s' % pw, TITLE, MB_OK | MB_ICONWARNING)


def admin_account_random_pw(aid):
    """一键为账号生成随机密码，同步本地留档并自动复制新密码。"""
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_admin()
        return
    pw = random_password(10)
    ok, obj, _ = post('/api/account_set', id=aid, **{'pass': pw})
    if not ok or not obj.get('ok'):
        show_error('设置随机密码失败', obj)
        return
    creds_remember(aid, acc.get('name', ''), pw)
    copied = copy_to_clipboard(pw)
    log_status('账号「%s」随机密码已设置%s' % (
        acc.get('name', ''), '并已复制到剪贴板' if copied else '：%s' % pw))
    load_accounts()


def choose_perms_dialog(owner, current=None):
    """账号权限复选框；返回权限列表，取消返回 None。"""
    current = set(current or [])
    result = {'val': None}
    W, CW = 430, 414
    WC = WNDCLASSEXW()
    WC.cbSize = ctypes.sizeof(WNDCLASSEXW)
    WC.hInstance = kernel32.GetModuleHandleW(None)
    WC.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    WC.hbrBackground = CARD_BRUSH
    WC.lpszClassName = 'PhoneSharePermDlg_' + uuid.uuid4().hex[:8]

    @WNDPROC
    def proc(hwnd, message, wparam, lparam):
        if message == WM_CREATE:
            pr = make_ctrl('Static', '选择这个账号可以使用的功能：', SS_LEFT, 18, 16, CW - 36, 24, hwnd, 0)
            if FONT:
                user32.SendMessageW(pr, WM_SETFONT, FONT, 1)
            labels = [('view', '浏览文件与文件夹'), ('download', '下载文件'),
                      ('upload', '上传文件'), ('message', '发送群聊消息')]
            for i, (key, text) in enumerate(labels):
                cid = 2701 + i
                h = make_ctrl('Button', text, 0x0003 | WS_TABSTOP, 18, 52 + i * 38, CW - 36, 30, hwnd, cid)
                if FONT:
                    user32.SendMessageW(h, WM_SETFONT, FONT, 1)
                user32.SendMessageW(h, 0x00F1, 1 if key in current else 0, 0)
            make_ctrl('Button', '确定', BS_OWNERDRAW | WS_TABSTOP, CW - 210, 220, 90, 36, hwnd, 2710)
            make_ctrl('Button', '取消', BS_OWNERDRAW | WS_TABSTOP, CW - 110, 220, 90, 36, hwnd, 2711)
            return 0
        if message == SP_DRAWITEM:
            try:
                dis = ctypes.cast(lparam, ctypes.POINTER(DRAWITEMSTRUCT)).contents
                if dis.CtlType == ODT_BUTTON:
                    draw_button(dis)
            except Exception:
                pass
            return 1
        if message == SP_CTLCOLORSTATIC:
            gdi32.SetTextColor(wparam, COL_TXT)
            gdi32.SetBkColor(wparam, COL_CARD)
            return CARD_BRUSH
        if message == WM_ERASEBKGND:
            rc = RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rc))
            user32.FillRect(wparam, ctypes.byref(rc), CARD_BRUSH)
            return 1
        if message == WM_COMMAND:
            cid = wparam & 0xFFFF
            if cid == 2710:
                result['val'] = [key for i, key in enumerate(('view', 'download', 'upload', 'message'))
                                 if user32.SendMessageW(user32.GetDlgItem(hwnd, 2701 + i), 0x00F0, 0, 0) == 1]
                user32.DestroyWindow(hwnd)
                return 0
            if cid in (2711, 2):
                user32.DestroyWindow(hwnd)
                return 0
        if message == WM_KEYDOWN and wparam == VK_ESCAPE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_CLOSE:
            user32.DestroyWindow(hwnd)
            return 0
        if message == WM_DESTROY and STATE.get('hwnd'):
            user32.PostMessageW(STATE['hwnd'], WM_INPUT_DONE, 0, 0)
        return user32.DefWindowProcW(hwnd, message, wparam, lparam)

    WC.lpfnWndProc = proc
    B_STYLE[2710] = 'primary'
    B_STYLE[2711] = 'default'
    user32.RegisterClassExW(ctypes.byref(WC))
    x = (user32.GetSystemMetrics(0) - W) // 2
    y = (user32.GetSystemMetrics(1) - 280) // 2
    hwnd = user32.CreateWindowExW(0, WC.lpszClassName, '账号权限', WS_OVERLAPPEDWINDOW,
                                  x, y, W, 280, owner, None, WC.hInstance, None)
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
    return result['val']


def load_accounts():
    owner = STATE.get('who_role', 'owner') == 'owner'
    if not owner:
        rows = [{'key': 'deny', 'title': '需要管理员身份', 'body': '当前登录身份：%s' % STATE.get('who', ''),
                 'desc': '只有管理员可以创建账号、分配权限和查看登录设备与操作记录',
                 'avatar': icon_av('lock'), 'actions': []}]
        for cid in (CID_D_ACC, CID_D_LOGIN, CID_D_AUDIT):
            cl_set(user32.GetDlgItem(STATE['hwnd'], cid), rows)
        log_status('账号管理需要管理员身份')
        return
    ok, acc, _ = api('GET', '/api/accounts')
    accounts = list(acc.get('items', [])) if ok and acc.get('ok') else []
    STATE['accounts'] = accounts
    creds = creds_load()
    rows = []
    for a in accounts:
        aid = a.get('id', '')
        expired = bool(a.get('expired'))
        enabled = bool(a.get('enabled', True))
        if expired:
            badge = ('已过期', COL_DANGER, COL_DANGER2)
            meta = '已过期'
        elif not enabled:
            badge = ('停用', COL_SUB, COL_BG)
            meta = '已停用'
        else:
            badge = ('启用', COL_OK, COL_OK2)
            meta = '已启用'
        rec = creds.get(aid) or {}
        pw_show = rec.get('pass') or '本机未留档（点「改密码」后可显示）'
        note_part = ('备注：%s · ' % a.get('note', '')) if a.get('note') else ''
        rows.append({
            'key': 'acc:' + aid, 'title': a.get('name', ''),
            'body': '账号：%s · 密码：%s' % (a.get('name', ''), pw_show),
            'desc': note_part + '权限：%s · 有效期：%s · 创建 %s · 最近登录 %s' % (
                perms_text(a.get('perms')), ttl_desc(a), date_short(a.get('created')) or '-',
                fmt_time(a.get('last')) if a.get('last') else '从未登录'),
            'meta': meta,
            'badge': badge,
            'avatar': {'text': (a.get('name', '') or '?')[:1], 'color': chat_color(a.get('name', ''))},
            'actions': [('复制', 'primary', 'copy:' + aid),
                        ('复制密码', 'default', 'copypw:' + aid),
                        ('随机密码', 'primary', 'randpw:' + aid),
                        ('自定义', 'primary', 'custom:' + aid),
                        ('改密码', 'default', 'pw:' + aid),
                        ('权限', 'default', 'perms:' + aid), ('有效期', 'default', 'ttl:' + aid),
                        ('备注', 'default', 'note:' + aid), ('登录设备', 'default', 'logins:' + aid),
                        ('停用' if enabled else '启用', 'default', 'toggle:' + aid),
                        ('删除', 'danger', 'del:' + aid)],
        })
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_D_ACC), rows,
           on_action=account_row_action, empty='还没有访问账号，点上方「新建账号」创建')
    aid = STATE.get('account_filter', '')
    query = ('?account_id=' + q(aid)) if aid else ''
    ok_l, lg, _ = api('GET', '/api/account_logins' + query)
    logins = list(lg.get('items', [])) if ok_l and lg.get('ok') else []
    STATE['account_logins'] = logins
    lrows = []
    for x in logins:
        device = ' '.join(v for v in (x.get('os'), x.get('model'), x.get('browser')) if v) or '未知设备'
        lrows.append({'key': 'l%s%s' % (x.get('t'), x.get('devid', '')), 'title': device,
                      'body': '%s · IP %s%s' % (x.get('name', ''), x.get('ip', ''),
                                               (' · ' + x.get('detail')) if x.get('detail') else ''),
                      'meta': fmt_time(x.get('t')), 'avatar': icon_av('monitor'),
                      'badge': ('成功', COL_OK, COL_OK2) if x.get('ok') else ('失败', COL_DANGER, COL_DANGER2),
                      'actions': []})
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_D_LOGIN), lrows,
           empty='还没有登录记录' if not aid else '这个账号还没有登录记录')
    ok_a, au, _ = api('GET', '/api/audit')
    audits = list(au.get('items', [])) if ok_a and au.get('ok') else []
    STATE['audit_rows'] = audits
    arows = [{'key': 'a%s%s' % (x.get('t'), i), 'title': x.get('action', ''),
              'body': '%s · %s' % (x.get('actor', ''), x.get('detail', '')),
              'meta': fmt_time(x.get('t')), 'avatar': icon_av('shield'), 'actions': []}
             for i, x in enumerate(audits)]
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_D_AUDIT), arows, empty='还没有后台操作记录')
    who = next((a.get('name', '') for a in accounts if a.get('id') == aid), '')
    log_status('账号 %d 个 · 登录记录 %d 条 · 操作记录 %d 条%s'
               % (len(accounts), len(logins), len(audits), (' · 当前筛选：' + who) if who else ''))


def account_row_action(row, key):
    action, aid = key.split(':', 1)
    if action == 'logins':
        STATE['account_filter'] = aid
        load_accounts()
        return
    if action == 'copy':
        copy_account_info(aid)
    elif action == 'copypw':
        copy_account_password(aid)
    elif action == 'randpw':
        admin_account_random_pw(aid)
    elif action == 'custom':
        admin_account_custom(aid)
    elif action == 'pw':
        admin_account_set_pw(aid)
    elif action == 'ttl':
        ttl_menu(aid)
    elif action == 'perms':
        perms_menu(aid)
    elif action == 'note':
        acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
        if not acc:
            return
        note = input_box(STATE['hwnd'], '账号备注', '输入备注（给谁用、什么用途，最多 60 字）：', acc.get('note', ''))
        if note is None:
            return
        ok, obj, _ = post('/api/account_set', id=aid, note=note.strip())
        if not ok or not obj.get('ok'):
            show_error('修改备注失败', obj)
            return
        load_accounts()
    elif action == 'toggle':
        admin_account_toggle(aid)
    elif action == 'del':
        admin_account_del(aid)


def load_devices():
    load_accounts()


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
# ---------- 系统设置视图（软件级设置，侧边栏齿轮进入） ----------
def load_system():
    prefs = load_prefs()
    owner = STATE.get('who_role', 'owner') == 'owner'
    ok, obj, _ = api('GET', '/api/root_info')
    share_root = ''
    if ok and obj.get('ok'):
        share_root = obj.get('path', '')
        STATE['share_root'] = share_root
    ok2, sh, _ = api('GET', '/api/share_info')
    port = str(sh.get('port', '?')) if ok2 and sh.get('ok') else '?'
    public = (sh.get('public') or '未开启') if ok2 and sh.get('ok') else '未开启'
    auto_on = autostart_state()
    ca = prefs.get('close_action') or 'ask'
    cache = cache_dir()
    rows = [
        {'key': 'autostart', 'title': '开机自启', 'body': '已开启' if auto_on else '已关闭',
         'desc': '开机后自动在托盘后台运行，不弹窗（写入当前用户启动项）',
         'avatar': icon_av('gear'),
         'actions': [('关闭自启' if auto_on else '开启自启',
                      'danger' if auto_on else 'primary', 'autostart')]},
        {'key': 'close', 'title': '关闭主窗口时', 'body': '当前：' + CLOSE_TXT.get(ca, '每次询问'),
         'desc': '点右上角关闭按钮（×）时的处理方式',
         'avatar': icon_av('lock'),
         'actions': [('每次询问', 'primary' if ca == 'ask' else 'default', 'close_ask'),
                     ('后台运行', 'primary' if ca == 'background' else 'default', 'close_bg'),
                     ('退出程序', 'primary' if ca == 'exit' else 'default', 'close_exit')]},
        {'key': 'cache', 'title': '缓存位置', 'body': cache,
         'desc': '图片缩略图与分享二维码等临时文件存放目录，可改到空间更大的磁盘',
         'avatar': icon_av('image'),
         'actions': [('更改目录', 'primary', 'cache_dir'), ('打开', 'default', 'cache_open'),
                     ('清理', 'default', 'cache_clean')]},
        {'key': 'share', 'title': '共享文件夹',
         'body': share_root or ('仅管理员可查看与修改' if not owner else '读取失败，请点右上角刷新'),
         'desc': '手机和网页端看到的文件都来自这个文件夹；更改后立即生效并记住',
         'avatar': icon_av('folder'),
         'actions': ([('更改目录', 'primary', 'share_dir'), ('打开', 'default', 'share_open')]
                     if owner else [])},
        {'key': 'thumb', 'title': '缩略图缓存', 'body': '清理服务端已生成的缩略图缓存',
         'desc': '清理后图片首次显示会重新生成缩略图',
         'avatar': icon_av('image'),
         'actions': ([('清理缓存', 'default', 'cache_clear_srv')] if owner else [])},
        {'key': 'theme', 'title': '外观主题',
         'body': '当前：' + _THEME_TXT.get(prefs.get('theme'), '跟随系统'),
         'desc': '跟随 Windows 深浅色，或固定浅色/深色；切换后重启桌面端生效',
         'avatar': icon_av('image'),
         'actions': [('跟随系统', 'primary' if prefs.get('theme') == 'system' else 'default', 'theme_system'),
                     ('浅色', 'primary' if prefs.get('theme') == 'light' else 'default', 'theme_light'),
                     ('深色', 'primary' if prefs.get('theme') == 'dark' else 'default', 'theme_dark')]},
        {'key': 'update', 'title': '自动检查更新',
         'body': '已开启' if prefs.get('update_check', True) else '已关闭',
         'desc': '启动时查 GitHub Releases 最新版，有新版才提示；失败静默',
         'avatar': icon_av('globe'),
         'actions': [('关闭' if prefs.get('update_check', True) else '开启',
                      'default', 'update_toggle'),
                     ('立即检查', 'primary', 'update_now')]},
        {'key': 'clip', 'title': '剪贴板同步',
         'body': '把本机剪贴板文字发到手机，或取手机发来的文字',
         'desc': '与网页端「剪贴板同步」共用，保留最近 20 条',
         'avatar': icon_av('chip'),
         'actions': [('发送本机剪贴板', 'primary', 'clip_send'),
                     ('取最新一条', 'default', 'clip_get')]},
        {'key': 'hist', 'title': '传输记录',
         'body': '最近的上传与下载（仅管理员）',
         'desc': '账号、文件、大小、时间',
         'avatar': icon_av('bell'),
         'actions': [('查看记录', 'primary', 'hist_view')]},
        {'key': 'diag', 'title': '本机环境', 'body': '一键检测并修复运行环境',
         'desc': '调用本机的「一键检测修复」脚本',
         'avatar': icon_av('gear'), 'actions': [('一键检测修复', 'primary', 'diag')]},
        {'key': 'port', 'title': '本机端口', 'body': port, 'avatar': icon_av('chip'),
         'desc': '桌面端、网页端、手机端共用此端口', 'actions': []},
        {'key': 'public', 'title': '⚠ 公网访问已开启' if public != '未开启' else '公网地址',
         'body': public, 'avatar': icon_av('globe'),
         'desc': ('任何人拿到此地址都能尝试登录；不用时请运行「停止公网访问」'
                  if public != '未开启' else '由桌面上的「启动公网访问」提供'), 'actions': []},
    ]
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_SYS_INFO), rows, on_action=system_row_action)
    log_status('系统设置已刷新')


def system_row_action(row, key):
    if key == 'autostart':
        on = not autostart_state()
        if autostart_set(on):
            log_status('开机自启已%s' % ('开启' if on else '关闭'))
            load_system()
    elif key in ('close_ask', 'close_bg', 'close_exit'):
        val = {'close_ask': 'ask', 'close_bg': 'background', 'close_exit': 'exit'}[key]
        PREFS['close_action'] = val
        save_prefs()
        log_status('关闭主窗口的行为已设为：%s' % CLOSE_TXT[val])
        load_system()
    elif key == 'cache_dir':
        folder = pick_dir(STATE['hwnd'], '选择缓存目录')
        if not folder:
            return
        PREFS['cache_dir'] = folder
        if not save_prefs():
            msgbox('缓存位置未能保存到本机设置文件，重启后可能恢复默认。\r\n'
                   '请检查 %s 的写入权限。' % PREFS_FILE,
                   TITLE, MB_OK | MB_ICONWARNING)
            return
        if STATE.get('grid'):
            grid_free_assets()
            grid_reset()
        share_refresh_qr(quiet=True)
        log_status('缓存目录已切换到：%s' % cache_dir())
        load_system()
    elif key == 'cache_open':
        try:
            os.startfile(cache_dir())
        except OSError as ex:
            msgbox('打开缓存目录失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
    elif key == 'cache_clean':
        d = cache_dir()
        n = 0
        try:
            for fn in os.listdir(d):
                p = os.path.join(d, fn)
                if os.path.isfile(p):
                    try:
                        os.remove(p)
                        n += 1
                    except OSError:
                        pass
        except OSError as ex:
            msgbox('清理缓存失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
            return
        if STATE.get('grid'):
            GRID['files'].clear()
            GRID['bmps'].clear()
        log_status('已清理缓存文件 %d 个' % n)
        load_system()
    elif key == 'share_dir':
        folder = pick_dir(STATE['hwnd'], '选择共享文件夹')
        if not folder:
            return
        ok, obj, _ = post('/api/root_set', path=folder)
        if not ok or not obj.get('ok'):
            show_error('切换共享文件夹失败', obj)
            return
        STATE['share_root'] = obj.get('path', folder)
        STATE['cur'] = ''
        log_status('共享文件夹已切换到：%s' % STATE['share_root'])
        load_system()
    elif key == 'share_open':
        d = STATE.get('share_root') or ''
        if d and os.path.isdir(d):
            try:
                os.startfile(d)
            except OSError as ex:
                msgbox('打开共享文件夹失败：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
        else:
            msgbox('共享文件夹路径不可用，请点右上角刷新后再试', TITLE, MB_OK | MB_ICONWARNING)
    elif key == 'cache_clear_srv':
        admin_clear_cache()
    elif key == 'diag':
        admin_diag()
    elif key in ('theme_system', 'theme_light', 'theme_dark'):
        PREFS['theme'] = key.split('_', 1)[1]
        save_prefs()
        log_status('外观主题已设为%s，重启桌面端后生效' % _THEME_TXT[PREFS['theme']])
        load_system()
    elif key == 'update_toggle':
        PREFS['update_check'] = not PREFS.get('update_check', True)
        save_prefs()
        load_system()
    elif key == 'update_now':
        check_update_async(manual=True)
    elif key == 'clip_send':
        clip_send_local()
    elif key == 'clip_get':
        clip_fetch_latest()
    elif key == 'hist_view':
        hist_view()



def _clipboard_text():
    """读本机剪贴板文字（CF_UNICODETEXT=13），没有返回 ''。"""
    if not user32.OpenClipboard(None):
        return ''
    try:
        h = user32.GetClipboardData(13)
        if not h:
            return ''
        ptr = kernel32.GlobalLock(h)
        if not ptr:
            return ''
        try:
            return ctypes.wstring_at(ptr)
        finally:
            kernel32.GlobalUnlock(h)
    except Exception:
        return ''
    finally:
        user32.CloseClipboard()


def clip_send_local():
    text = _clipboard_text()
    if not text.strip():
        msgbox('本机剪贴板里没有文字', TITLE, MB_OK | MB_ICONWARNING)
        return
    ok, obj, _ = post('/api/clipboard', text=text[:20000])
    if ok and obj.get('ok'):
        log_status('已把本机剪贴板同步到手机/网页端')
    else:
        show_error('剪贴板同步失败', obj)


def clip_fetch_latest():
    ok, obj, _ = api('GET', '/api/clipboard')
    items = obj.get('items') if ok and obj.get('ok') else None
    if not items:
        msgbox('还没有同步过的文字', TITLE, MB_OK | MB_ICONINFORMATION)
        return
    latest = items[0]
    if copy_to_clipboard(latest.get('text', '')):
        log_status('已复制最新剪贴板文字（来自 %s）' % latest.get('actor', ''))
    else:
        msgbox(latest.get('text', ''), '剪贴板最新一条', MB_OK | MB_ICONINFORMATION)


def hist_view():
    ok, obj, _ = api('GET', '/api/transfer_history?limit=30')
    if not ok or not obj.get('ok'):
        show_error('读取传输记录失败', obj)
        return
    lines = []
    for it in obj.get('items', []):
        when = time.strftime('%m-%d %H:%M', time.localtime(it.get('t', 0)))
        kind = '上传' if it.get('kind') == 'upload' else '下载'
        lines.append('%s  %s  %s  %s  %s' % (
            when, kind, it.get('actor', ''), it.get('path', ''),
            human_size(it.get('size', 0))))
    msgbox('\r\n'.join(lines) or '还没有传输记录', '传输记录（最近 30 条）',
           MB_OK | MB_ICONINFORMATION)


def human_size(n):
    n = int(n or 0)
    if n >= 1073741824:
        return '%.2f GB' % (n / 1073741824)
    if n >= 1048576:
        return '%.1f MB' % (n / 1048576)
    if n >= 1024:
        return '%.0f KB' % (n / 1024)
    return '%d B' % n


def check_update_async(manual=False):
    """后台查 GitHub 最新版；有新版才弹窗，失败静默（手动检查时才反馈）。"""
    def work():
        rel = _check_update(VER)
        if rel:
            if msgbox('发现新版本 v%s（当前 v%s）。\r\n\r\n点「确定」打开下载页。'
                      % (rel['tag'], VER), '手机互传有新版本',
                      MB_OKCANCEL | MB_ICONINFORMATION) == 1:
                try:
                    os.startfile(rel['url'])
                except OSError:
                    pass
        elif manual:
            msgbox('当前已是最新版本 v%s（或暂时连不上 GitHub）' % VER,
                   TITLE, MB_OK | MB_ICONINFORMATION)
    threading.Thread(target=work, daemon=True).start()


def load_admin():
    ok, st, _ = api('GET', '/api/settings')
    ok2, sh, _ = api('GET', '/api/share_info')
    ok3, dl, _ = api('GET', '/api/dev_list')
    if not ok and isinstance(st, dict) and '只有管理员' in str(st.get('error', '')):
        rows = [{'key': 'deny', 'title': '需要管理员身份',
                 'body': '当前登录身份为「%s」' % (STATE.get('who') or '访客'),
                 'desc': '访问账号只能使用管理员分配的功能，不能管理后台；可在左下角「登录人」切换回管理员',
                 'avatar': icon_av('lock'), 'actions': []}]
        cl_set(user32.GetDlgItem(STATE['hwnd'], CID_M_INFO), rows)
        log_status('后台设置需要管理员身份')
        return
    has_token = bool(ok and st.get('ok') and st.get('has_token'))
    maxfails = st.get('maxfails', '?') if ok and st.get('ok') else '?'
    locksec = st.get('locksec', '?') if ok and st.get('ok') else '?'
    strict = bool(ok3 and dl.get('ok') and dl.get('strict'))
    ok4, acc, _ = api('GET', '/api/accounts')
    accounts = list(acc.get('items', [])) if ok4 and acc.get('ok') else []
    STATE['accounts'] = accounts
    rows = [
        {'key': 'pw', 'title': '管理员口令', 'body': '已设置' if has_token else '未设置',
         'desc': '进入桌面版与后台管理需要验证；修改前需输入当前口令',
         'avatar': icon_av('key'), 'actions': [('修改口令', 'primary', 'pw')]},
        {'key': 'bancfg', 'title': '安全策略',
         'body': '连续输错 %s 次后封禁 %s 秒' % (maxfails, locksec),
         'desc': '按 IP 限制口令与账号密码的连续错误尝试',
         'avatar': icon_av('shield'), 'actions': [('修改策略', 'default', 'bancfg')]},
        {'key': 'strict', 'title': '设备严格模式', 'body': '已开启' if strict else '已关闭',
         'desc': '开启后新设备需要管理员允许才能访问',
         'avatar': icon_av('device'), 'actions': [('查看状态', 'default', 'strict')]},
        {'key': 'lock', 'title': '私人空间', 'body': '可立即上锁，或凭管理员口令解锁',
         'desc': '上锁后进入私人空间需要重新输入管理员口令',
         'avatar': icon_av('lock'),
         'actions': [('锁定', 'default', 'lock'), ('解锁', 'primary', 'unlock')]},
        {'key': 'acc_new', 'title': '账号管理',
         'body': ('已创建 %d 个访问账号' % len(accounts)) if accounts else '还没有创建访问账号',
         'desc': '在左侧「账号」页创建账号、设置独立密码与备注、分配权限，并查看登录设备和操作记录',
         'avatar': icon_av('user'), 'actions': [('打开账号页', 'primary', 'acc_open')]},
    ]
    cl_set(user32.GetDlgItem(STATE['hwnd'], CID_M_INFO), rows, on_action=admin_row_action)
    log_status('后台设置已刷新')


def admin_row_action(row, key):
    if key == 'pw':
        admin_change_pw('口令码')
    elif key == 'bancfg':
        admin_bancfg()
    elif key == 'strict':
        device_strict()
    elif key == 'lock':
        admin_lock()
    elif key == 'unlock':
        admin_unlock()
    elif key == 'acc_add':
        admin_account_add()
    elif key == 'acc_open':
        switch_view('devices')
    elif key.startswith('acc_pw:'):
        admin_account_set_pw(key.split(':', 1)[1])
    elif key.startswith('acc_toggle:'):
        admin_account_toggle(key.split(':', 1)[1])
    elif key.startswith('acc_del:'):
        admin_account_del(key.split(':', 1)[1])


def admin_account_custom(aid=None):
    """自定义账号与密码：顶部入口新建，账号行入口修改已有账号。

    一次表单填写账号名与密码，成功后同步本机口令留档与卡片显示，不弹成功对话框。
    """
    is_edit = bool(aid)
    acc = None
    if is_edit:
        acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
        if not acc:
            load_admin()
            return
    rec = (creds_load().get(aid) or {}) if is_edit else {}
    name_default = acc.get('name', '') if acc else ''
    pw_default = rec.get('pass', '') if acc else ''
    tip = ('为账号「%s」自定义账号名与登录密码。\n'
           '账号名 2-20 个字符且不含空格；密码留空表示保持原密码，填写则需至少 6 位并立即生效。'
           % name_default) if is_edit else (
           '自定义新账号的登录账号名与密码。\n'
           '账号名 2-20 个字符且不含空格；密码至少 6 位。创建后可在账号行调整权限与有效期。')
    val = account_custom_dialog(STATE['hwnd'],
                                '自定义账号与密码' if is_edit else '新建自定义账号',
                                tip, name_default, pw_default)
    if val is None:
        return
    name, pw = val['name'], val['pass']
    bad = set(' ：:' + chr(9) + chr(10) + chr(13) + '/' + chr(92) + '|<>"' + chr(39))
    if not (2 <= len(name) <= 20) or any(ch in bad for ch in name):
        msgbox('账号名需 2-20 个字符，不能含空格或特殊符号', TITLE, MB_OK | MB_ICONWARNING)
        return
    if is_edit:
        payload = {'id': aid}
        final_pw = pw_default
        if name != acc.get('name', ''):
            payload['name'] = name
        if pw:
            if len(pw) < 6:
                msgbox('密码至少 6 位', TITLE, MB_OK | MB_ICONWARNING)
                return
            payload['pass'] = pw
            final_pw = pw
        if len(payload) == 1:
            return
        ok, obj, _ = post('/api/account_set', **payload)
        if not ok or not obj.get('ok'):
            show_error('自定义账号失败', obj)
            return
        if final_pw:
            creds_remember(aid, name, final_pw)
        log_status('账号「%s」已更新%s' % (name, '（密码同步更新）' if pw else ''))
        load_accounts()
        return
    if len(pw) < 6:
        msgbox('密码至少 6 位', TITLE, MB_OK | MB_ICONWARNING)
        return
    ok, obj, _ = post('/api/account_add', **{'name': name, 'pass': pw,
                                            'note': '', 'perms': ['view', 'upload'], 'days': 0})
    if not ok or not obj.get('ok'):
        show_error('新建自定义账号失败', obj)
        return
    creds_remember(obj.get('id', ''), name, pw)
    url = STATE.get('share_public') or STATE.get('share_lan') or STATE['base']
    copied = copy_to_clipboard('网址：%s\r\n账号：%s\r\n密码：%s' % (url, name, pw))
    log_status('自定义账号已创建：%s · 权限：浏览、上传 · 有效期：永不过期%s'
               % (name, ' · 登录信息已复制' if copied else ''))
    switch_view('devices')


def admin_account_add():
    admin_account_custom()


def admin_account_temp():
    """一键创建临时账号：自动生成账号名与密码，默认 7 天、浏览+上传权限。

    不弹任何对话框——点一下就创建好，信息自动复制到剪贴板。
    有效期和权限可在账号行内随时调整。
    """
    days = 7
    perms = ['view', 'upload']
    name = gen_temp_name()
    if not name:
        return
    pw = random_password(10)
    ok, obj, _ = post('/api/account_add', **{'name': name, 'pass': pw,
                                            'note': '临时账号', 'perms': perms, 'days': days})
    if not ok or not obj.get('ok'):
        show_error('创建临时账号失败', obj)
        return
    creds_remember(obj.get('id', ''), name, pw)
    url = STATE.get('share_public') or STATE.get('share_lan') or STATE['base']
    text = ('网址：%s\r\n账号：%s\r\n密码：%s\r\n有效期：%s\r\n权限：%s'
            % (url, name, pw, ttl_text(days), perms_text(perms)))
    copied = copy_to_clipboard(text)
    log_status('临时账号已创建：%s（%s，%s）%s'
               % (name, ttl_text(days), perms_text(perms),
                  '· 信息已复制' if copied else ''))
    switch_view('devices')


def gen_temp_name():
    """生成不重复的临时账号名，如 临时_1206_ab12。"""
    stamp = time.strftime('%m%d')
    existing = {a.get('name', '') for a in STATE.get('accounts', [])}
    for _ in range(30):
        suffix = ''.join(random.choice('abcdefghijkmnpqrstuvwxyz23456789') for _ in range(4))
        name = '临时_%s_%s' % (stamp, suffix)
        if name not in existing:
            return name
    return None


def admin_account_set_pw(aid):
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_admin()
        return
    cur_pw = (creds_load().get(aid) or {}).get('pass')
    tip = '为账号「%s」设置新密码（至少 6 位；改后旧密码与已登录设备立即失效）' % acc.get('name', '')
    if cur_pw:
        tip += '；当前密码：%s' % cur_pw
    pw = input_box(STATE['hwnd'], '重置账号密码', tip + '：', '', password=True)
    if not pw:
        return
    ok, obj, _ = post('/api/account_set', id=aid, **{'pass': pw.strip()})
    if not ok or not obj.get('ok'):
        show_error('修改密码失败', obj)
        return
    creds_remember(aid, acc.get('name', ''), pw.strip())
    log_status('账号「%s」密码已更新' % acc.get('name', ''))
    load_accounts()




def admin_account_toggle(aid):
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_admin()
        return
    new_val = 0 if acc.get('enabled', True) else 1
    ok, obj, _ = post('/api/account_set', id=aid, enabled=new_val)
    if not ok or not obj.get('ok'):
        show_error('操作失败', obj)
        return
    log_status('账号「%s」已%s' % (acc.get('name', ''), '启用' if new_val else '停用'))
    load_accounts()


def admin_account_del(aid):
    acc = next((a for a in STATE.get('accounts', []) if a.get('id') == aid), None)
    if not acc:
        load_admin()
        return
    ans = input_box(STATE['hwnd'], '删除访问账号',
                    '删除后该账号立即无法登录。请手打「删除」两个字确认：\r\n%s' % acc.get('name', ''))
    if ans != '删除':
        return
    ok, obj, _ = post('/api/account_del', id=aid)
    if not ok or not obj.get('ok'):
        show_error('删除账号失败', obj)
        return
    log_status('账号「%s」已删除' % acc.get('name', ''))
    creds_forget(aid)
    if STATE.get('account_filter') == aid:
        STATE['account_filter'] = ''
    load_accounts()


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


# ---------- 网页风格绘制（卡片 / 胶囊按钮 / 右键菜单） ----------
def _fill_rect(hdc, l, t, r, b, brush):
    rc = RECT(l, t, r, b)
    user32.FillRect(hdc, ctypes.byref(rc), brush)


def draw_pill(hdc, l, t, r, b, fill, border, radius=14):
    br = gdi32.CreateSolidBrush(fill)
    pen = gdi32.CreatePen(0, 1, border)
    ob = gdi32.SelectObject(hdc, br)
    op = gdi32.SelectObject(hdc, pen)
    gdi32.RoundRect(hdc, l, t, r, b, radius, radius)
    gdi32.SelectObject(hdc, ob)
    gdi32.SelectObject(hdc, op)
    gdi32.DeleteObject(br)
    gdi32.DeleteObject(pen)


def draw_card(hdc, l, t, r, b, radius=16):
    draw_pill(hdc, l, t, r, b, COL_CARD, COL_LINE, radius)


def paint_chrome(hdc, cw, ch):
    """主窗口背景：灰底 + 左侧白色侧边栏 + 顶部工具栏卡片 + 内容卡片。"""
    _fill_rect(hdc, 0, 0, cw, ch, BG_BRUSH)
    cards = STATE.get('cards')
    if not cards:
        return
    sb = cards['sidebar']
    _fill_rect(hdc, 0, 0, sb[2], sb[3], CARD_BRUSH)
    pen = gdi32.CreatePen(0, 1, COL_LINE)
    old = gdi32.SelectObject(hdc, pen)
    gdi32.MoveToEx(hdc, sb[2] - 1, 0, None)
    gdi32.LineTo(hdc, sb[2] - 1, ch)
    gdi32.SelectObject(hdc, old)
    gdi32.DeleteObject(pen)
    draw_app_logo(hdc, 16, 15, 32)
    gdi32.SetBkMode(hdc, TRANSPARENT)
    gdi32.SetTextColor(hdc, COL_TXT)
    of = gdi32.SelectObject(hdc, FONT_BRAND)
    user32.DrawTextW(hdc, '手机互传', -1, ctypes.byref(RECT(56, 14, sb[2] - 6, 42)),
                     DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
    gdi32.SelectObject(hdc, FONT_SMALL)
    gdi32.SetTextColor(hdc, COL_SUB)
    user32.DrawTextW(hdc, '桌面版 v' + VER, -1, ctypes.byref(RECT(57, 42, sb[2] - 6, 62)),
                     DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
    gdi32.SelectObject(hdc, of)
    pen2 = gdi32.CreatePen(0, 1, COL_LINE)
    old2 = gdi32.SelectObject(hdc, pen2)
    gdi32.MoveToEx(hdc, 12, sb[3] - 104, None)
    gdi32.LineTo(hdc, sb[2] - 12, sb[3] - 104)
    gdi32.SelectObject(hdc, old2)
    gdi32.DeleteObject(pen2)
    for key in ('toolbar', 'content'):
        l, t, rr, b = cards[key]
        if rr > l + 8 and b > t + 8:
            draw_card(hdc, l, t, rr, b)


def draw_button(dis):
    cid = int(dis.CtlID)
    text = get_text(dis.hwndItem)
    r = dis.rcItem
    hdc = dis.hDC
    is_nav = cid in VIEW_OF_NAV
    active = is_nav and VIEW_OF_NAV[cid] == STATE['view']
    pressed = bool(dis.itemState & ODS_SELECTED)
    disabled = bool(dis.itemState & ODS_DISABLED)
    font = FONT
    align = DT_CENTER
    fill, border, tcol = COL_CARD, COL_LINE, COL_TXT
    if is_nav:
        fill, border = COL_CARD, COL_CARD
        if active:
            fill, border, tcol, font = COL_ACCENT2, COL_ACCENT2, COL_ACCENT, FONT_BOLD
        elif pressed:
            fill, border = COL_CARD2, COL_CARD2
        align = DT_LEFT
    else:
        style = B_STYLE.get(cid, 'default')
        if cid == CID_SYS_GEAR and STATE.get('view') == 'system':
            fill, border, tcol, font = COL_ACCENT2, COL_ACCENT, COL_ACCENT, FONT_BOLD
        elif style == 'primary':
            fill = COL_ACCENT_DK if pressed else COL_ACCENT
            border = fill
            tcol = COL_CARD
            font = FONT_BOLD
        elif style == 'danger':
            fill = rgb(250, 224, 224) if pressed else COL_DANGER2
            border = COL_DANGER_LINE
            tcol = COL_DANGER
        elif pressed:
            fill, border = COL_CARD2, COL_LINE
    if disabled:
        tcol = COL_SUB
    draw_pill(hdc, r.left, r.top, r.right, r.bottom, fill, border, 14)
    if is_nav and active:
        br = gdi32.CreateSolidBrush(COL_ACCENT)
        _fill_rect(hdc, r.left + 1, r.top + 9, r.left + 4, r.bottom - 9, br)
        gdi32.DeleteObject(br)
    if cid == CID_SYS_GEAR:
        gpg = gp_open(hdc)
        if gpg:
            draw_glyph(gpg, 'gear',
                       COL_ACCENT if (STATE.get('view') == 'system' or pressed) else COL_SUB,
                       (r.left + r.right) / 2.0, (r.top + r.bottom) / 2.0)
            gdiplus.GdipDeleteGraphics(gpg)
        return
    if cid == CID_USER_BTN:
        nm = STATE.get('who') or '管理员'
        draw_avatar(hdc, {'text': nm[:1], 'color': COL_ACCENT if STATE.get('who_role') == 'owner' else COL_OK},
                    r.left + 8, r.top + max(0, (r.bottom - r.top - 24) // 2), 24)
        gdi32.SetBkMode(hdc, TRANSPARENT)
        gdi32.SetTextColor(hdc, tcol)
        ofu = gdi32.SelectObject(hdc, FONT)
        tr = RECT(r.left + 38, r.top, r.right - 2, r.bottom)
        user32.DrawTextW(hdc, nm + ' ▾', -1, ctypes.byref(tr),
                         DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
        gdi32.SelectObject(hdc, ofu)
        return
    gdi32.SetBkMode(hdc, TRANSPARENT)
    gdi32.SetTextColor(hdc, tcol)
    oldf = gdi32.SelectObject(hdc, font)
    off = 1 if pressed else 0
    tx = r.left + (16 if align == DT_LEFT else 0) + off
    rc = RECT(tx, r.top + off, r.right, r.bottom + off)
    user32.DrawTextW(hdc, text, -1, ctypes.byref(rc),
                     align | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
    gdi32.SelectObject(hdc, oldf)


# ---------- 自定义右键菜单（网页风格） ----------
MENU = {'hwnd': None, 'items': [], 'hover': -1, 'result': None, 'rows': []}


def _menu_hit(x, y):
    for i, row in enumerate(MENU['rows']):
        if row[1] <= y < row[3]:
            return i
    return -1


@WNDPROC
def menu_proc(hwnd, message, wparam, lparam):
    if message == WM_PAINT:
        ps = PAINTSTRUCT()
        hdc = user32.BeginPaint(hwnd, ctypes.byref(ps))
        rc = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(rc))
        _fill_rect(hdc, 0, 0, rc.right, rc.bottom, CARD_BRUSH)
        gdi32.SetBkMode(hdc, TRANSPARENT)
        for i, (label, cb, kind) in enumerate(MENU['items']):
            row = MENU['rows'][i]
            if kind == 'sep':
                pen = gdi32.CreatePen(0, 1, COL_LINE)
                old = gdi32.SelectObject(hdc, pen)
                gdi32.MoveToEx(hdc, 10, (row[1] + row[3]) // 2, None)
                gdi32.LineTo(hdc, rc.right - 10, (row[1] + row[3]) // 2)
                gdi32.SelectObject(hdc, old)
                gdi32.DeleteObject(pen)
                continue
            if i == MENU['hover']:
                hl = COL_DANGER2 if kind == 'danger' else COL_CARD2
                br = gdi32.CreateSolidBrush(hl)
                _fill_rect(hdc, row[0] + 4, row[1], row[2] - 4, row[3], br)
                gdi32.DeleteObject(br)
            gdi32.SetTextColor(hdc, COL_DANGER if kind == 'danger' else COL_TXT)
            of = gdi32.SelectObject(hdc, FONT)
            tr = RECT(row[0] + 16, row[1], row[2], row[3])
            user32.DrawTextW(hdc, label, -1, ctypes.byref(tr),
                             DT_LEFT | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
            gdi32.SelectObject(hdc, of)
        pen = gdi32.CreatePen(0, 1, COL_LINE)
        old = gdi32.SelectObject(hdc, pen)
        ob = gdi32.SelectObject(hdc, gdi32.GetStockObject(5))    # NULL_BRUSH
        gdi32.Rectangle(hdc, 0, 0, rc.right, rc.bottom)
        gdi32.SelectObject(hdc, old)
        gdi32.SelectObject(hdc, ob)
        gdi32.DeleteObject(pen)
        user32.EndPaint(hwnd, ctypes.byref(ps))
        return 0
    if message == WM_MOUSEMOVE:
        x = ctypes.c_short(lparam & 0xFFFF).value
        y = ctypes.c_short((lparam >> 16) & 0xFFFF).value
        idx = _menu_hit(x, y)
        if idx != MENU['hover']:
            MENU['hover'] = idx
            user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_LBUTTONUP:
        x = ctypes.c_short(lparam & 0xFFFF).value
        y = ctypes.c_short((lparam >> 16) & 0xFFFF).value
        idx = _menu_hit(x, y)
        if 0 <= idx < len(MENU['items']) and MENU['items'][idx][2] != 'sep':
            MENU['result'] = idx
        user32.DestroyWindow(hwnd)
        return 0
    if message == WM_KEYDOWN:
        if wparam == VK_ESCAPE:
            user32.DestroyWindow(hwnd)
        return 0
    if message == WM_KILLFOCUS:
        user32.DestroyWindow(hwnd)
        return 0
    if message == WM_CLOSE:
        user32.DestroyWindow(hwnd)
        return 0
    if message == WM_DESTROY:
        user32.ReleaseCapture()
        if STATE.get('hwnd'):
            user32.PostMessageW(STATE['hwnd'], WM_INPUT_DONE, 0, 0)
        return 0
    return user32.DefWindowProcW(hwnd, message, wparam, lparam)


def open_popup_menu(owner, items):
    """弹出网页风格菜单；items 为 (文字, 回调, 类型) 列表，类型取 normal/danger/sep。"""
    w = 0
    for label, cb, kind in items:
        if kind != 'sep':
            w = max(w, sum(15 if ord(ch) > 127 else 8 for ch in label) + 48)
    w = max(176, min(340, w))
    pad = 6
    rows = []
    y = pad
    for label, cb, kind in items:
        hh = 9 if kind == 'sep' else 34
        rows.append((pad, y, w - pad, y + hh))
        y += hh
    hgt = y + pad
    pt = wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(pt))
    sw, sh = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
    x = min(pt.x, sw - w - 8)
    y0 = min(pt.y, sh - hgt - 8)
    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.hInstance = kernel32.GetModuleHandleW(None)
    wc.lpfnWndProc = menu_proc
    wc.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    wc.hbrBackground = CARD_BRUSH
    wc.lpszClassName = 'PhoneShareMenu'
    user32.RegisterClassExW(ctypes.byref(wc))
    MENU.update(items=items, hover=-1, result=None, rows=rows)
    hwnd = user32.CreateWindowExW(WS_EX_TOPMOST | WS_EX_TOOLWINDOW, 'PhoneShareMenu',
                                  '', WS_POPUP | WS_VISIBLE, x, y0, w, hgt,
                                  owner, None, wc.hInstance, None)
    if not hwnd:
        return
    MENU['hwnd'] = hwnd
    user32.ShowWindow(hwnd, SW_SHOW)
    user32.SetForegroundWindow(hwnd)
    user32.SetFocus(hwnd)
    user32.SetCapture(hwnd)
    m = MSG()
    while user32.IsWindow(hwnd):
        r = user32.GetMessageW(ctypes.byref(m), None, 0, 0)
        if r <= 0:
            break
        user32.TranslateMessage(ctypes.byref(m))
        user32.DispatchMessageW(ctypes.byref(m))
    MENU['hwnd'] = None
    idx = MENU['result']
    if idx is not None and 0 <= idx < len(items):
        cb = items[idx][1]
        if cb:
            cb()


def file_context_menu(hit_idx=None):
    """文件磁贴右键菜单：按选中项类型与数量给出网页端等价操作。"""
    grid = STATE.get('grid')
    if not grid:
        return
    if hit_idx is None:
        pt = wintypes.POINT()
        user32.GetCursorPos(ctypes.byref(pt))
        user32.ScreenToClient(grid, ctypes.byref(pt))
        hit = grid_hit(grid, pt.x, pt.y)
    else:
        hit = hit_idx
    entries = STATE['entries']
    if 0 <= hit < len(entries) and hit not in GRID['sel']:
        GRID['sel'] = {hit}
        GRID['anchor'] = hit
        user32.InvalidateRect(grid, None, False)
    sel = selected_files()
    if STATE['file_mode'] == 'recycle':
        if sel:
            items = [('还原', do_restore, 'normal'),
                     ('彻底删除', do_purge, 'danger')]
        else:
            items = [('刷新回收站', load_deleted, 'normal')]
    elif hit < 0 or not sel:
        items = [('新建文件夹', do_mkdir, 'normal'),
                 ('上传文件', do_upload, 'normal'),
                 ('打包下载当前目录', do_zip, 'normal'),
                 ('全选', select_all_list, 'normal'),
                 ('刷新', lambda: load_dir(STATE['cur']), 'normal')]
    elif len(sel) > 1:
        items = [('打包下载所选（%d 项）' % len(sel), do_zip, 'normal'),
                 ('删除所选（%d 项）' % len(sel), do_delete, 'danger')]
    else:
        e = sel[0]
        if e.get('type') == 'dir':
            items = [('打开文件夹', lambda: load_dir(e.get('path') or e.get('name', '')), 'normal'),
                     ('打包下载', do_zip, 'normal'),
                     ('重命名', do_rename, 'normal'),
                     ('sep', None, 'sep'),
                     ('删除（移入回收站）', do_delete, 'danger')]
        else:
            items = [('打开', lambda: do_download(True), 'normal'),
                     ('下载到…', lambda: do_download(False), 'normal'),
                     ('打包下载', do_zip, 'normal'),
                     ('重命名', do_rename, 'normal'),
                     ('sep', None, 'sep'),
                     ('删除（移入回收站）', do_delete, 'danger')]
    open_popup_menu(STATE['hwnd'], items)


# ---------- 通用卡片列表（每一行自带操作按钮，仿网页端列表样式） ----------
DT_CALCRECT = 0x0400
DT_RIGHT = 0x00000002
CL_PAD = 14
CL_ROW_GAP = 10
CL_PAD_Y = 11
CL_AV = 42
COL_WARN = rgb(190, 110, 20)
COL_WARN2 = rgb(255, 241, 227)
COL_OK = rgb(24, 140, 80)
COL_OK2 = rgb(226, 246, 234)
CL = {}


def cl_state(hwnd):
    st = CL.get(hwnd)
    if st is None:
        st = CL[hwnd] = {'rows': [], 'on_action': None, 'on_pick': None, 'on_dbl': None,
                         'sel': None, 'hover': -1, 'hot': None, 'pressed': None,
                         'scroll': 0, 'layout': [], 'content_h': 0, 'cw': 0,
                         'empty': '暂无内容', 'tracking': False}
    return st


def cl_text_w(hdc, text, font):
    if not text:
        return 0
    old = gdi32.SelectObject(hdc, font)
    sz = wintypes.SIZE()
    s = str(text)
    gdi32.GetTextExtentPoint32W(hdc, s, len(s), ctypes.byref(sz))
    gdi32.SelectObject(hdc, old)
    return int(sz.cx)


def cl_text_h(hdc, text, width, font):
    if not text:
        return 0
    old = gdi32.SelectObject(hdc, font)
    rc = RECT(0, 0, max(24, int(width)), 0)
    user32.DrawTextW(hdc, str(text), -1, ctypes.byref(rc), DT_WORDBREAK | DT_NOPREFIX | DT_CALCRECT)
    gdi32.SelectObject(hdc, old)
    return max(0, rc.bottom - rc.top)


def act_pill_colors(style, hot):
    if style == 'primary':
        c = COL_ACCENT_DK if hot else COL_ACCENT
        return c, c
    if style == 'danger':
        return (rgb(250, 214, 214) if hot else COL_DANGER2), COL_DANGER_LINE
    return (COL_ACCENT2 if hot else COL_CARD), (COL_ACCENT if hot else COL_LINE)


def act_pill_text(style, hot):
    if style == 'primary':
        return COL_CARD
    if style == 'danger':
        return COL_DANGER
    return COL_ACCENT if hot else COL_TXT


def cl_actions_width(actions):
    w = 0
    for i, a in enumerate(actions):
        w += button_width(a[0], 22, 54)
        if i:
            w += 8
    return w


def cl_layout(hwnd, cw):
    st = cl_state(hwnd)
    rows = st['rows']
    hdc = user32.GetDC(hwnd)
    items = []
    y = CL_PAD
    right = max(120, cw - CL_PAD)
    for i, r in enumerate(rows):
        av = r.get('avatar')
        av_w = (CL_AV + 12) if av else 0
        left = CL_PAD + av_w
        actions = r.get('actions') or []
        aw = cl_actions_width(actions)
        meta = str(r.get('meta') or '')
        mw = cl_text_w(hdc, meta, FONT_SMALL) if meta else 0
        badge = r.get('badge')
        bw = (cl_text_w(hdc, badge[0], FONT_SMALL) + 20) if badge else 0
        rc_w = 0
        if actions:
            rc_w = aw
        elif badge:
            rc_w = bw
        rc_w = max(rc_w, mw)
        rc_h = 0
        if meta:
            rc_h += 18
        if actions:
            rc_h += (6 if meta else 0) + 28
        elif badge:
            rc_h += (6 if meta else 0) + 22
        text_w = max(120, right - left - (rc_w + 16 if rc_w else 0))
        title = str(r.get('title') or '')
        body = str(r.get('body') or '')
        desc = str(r.get('desc') or '')
        th = cl_text_h(hdc, title, text_w, FONT_BOLD) if title else 0
        bh = cl_text_h(hdc, body, text_w, FONT) if body else 0
        dh = cl_text_h(hdc, desc, text_w, FONT_SMALL) if desc else 0
        content_h = th + ((bh + 2) if bh else 0) + ((dh + 4) if dh else 0)
        inner_h = max(content_h, rc_h, (CL_AV if av else 0), 24)
        h_row = inner_h + CL_PAD_Y * 2
        item = {'idx': i, 'row': r, 'rect': (CL_PAD, y, right, y + h_row),
                'text_x': left, 'text_w': text_w, 'content_h': content_h,
                'th': th, 'bh': bh, 'dh': dh,
                'act_rects': [], 'badge_rect': None, 'meta_rect': None}
        rx = right - rc_w
        ry = y + CL_PAD_Y
        if meta:
            item['meta_rect'] = (rx, ry, right, ry + 18)
            ry += 24
        elif rc_h and rc_h < inner_h:
            ry = y + (h_row - rc_h) // 2
        if actions:
            ax = rx
            for text, style, key in actions:
                w = button_width(text, 22, 54)
                item['act_rects'].append(((ax, ry, ax + w, ry + 28), key, style, text))
                ax += w + 8
        elif badge:
            item['badge_rect'] = (rx + rc_w - bw, ry, right, ry + 22)
        items.append(item)
        y += h_row + CL_ROW_GAP
    user32.ReleaseDC(hwnd, hdc)
    st['layout'] = items
    st['cw'] = cw
    st['content_h'] = (y - CL_ROW_GAP + CL_PAD) if rows else 0
    return items


def cl_sync_scroll(hwnd, cw=None):
    st = cl_state(hwnd)
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    cw = rc.right if cw is None else cw
    cl_layout(hwnd, cw)
    page = max(1, rc.bottom - rc.top)
    max_scroll = max(0, st['content_h'] - page)
    st['scroll'] = max(0, min(max_scroll, st['scroll']))
    si = SCROLLINFO()
    si.cbSize = ctypes.sizeof(SCROLLINFO)
    si.fMask = SIF_RANGE | SIF_PAGE | SIF_POS
    si.nMin = 0
    si.nMax = max(0, st['content_h'] - 1)
    si.nPage = page
    si.nPos = st['scroll']
    user32.SetScrollInfo(hwnd, SB_VERT, ctypes.byref(si), True)
    return page, max_scroll


def cl_paint(hwnd):
    ps = PAINTSTRUCT()
    hdc0 = user32.BeginPaint(hwnd, ctypes.byref(ps))
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    cw, ch = max(1, rc.right), max(1, rc.bottom)
    mem = gdi32.CreateCompatibleDC(hdc0)
    bmp = gdi32.CreateCompatibleBitmap(hdc0, cw, ch)
    old_bmp = gdi32.SelectObject(mem, bmp)
    hdc = mem
    g = gp_open(hdc)
    _fill_rect(hdc, 0, 0, cw, ch, CARD_BRUSH)
    st = cl_state(hwnd)
    items = cl_layout(hwnd, cw)
    rows = st['rows']
    gdi32.SetBkMode(hdc, TRANSPARENT)
    if not rows:
        gdi32.SetTextColor(hdc, COL_SUB)
        old = gdi32.SelectObject(hdc, FONT)
        er = RECT(0, 0, cw, ch)
        user32.DrawTextW(hdc, st.get('empty') or '暂无内容', -1, ctypes.byref(er),
                         DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
        gdi32.SelectObject(hdc, old)
        if g:
            gdiplus.GdipDeleteGraphics(g)
        db_blit(hdc0, mem, bmp, old_bmp, cw, ch)
        user32.EndPaint(hwnd, ctypes.byref(ps))
        return
    scroll = st['scroll']
    for it in items:
        l, t, r, b = it['rect']
        t -= scroll
        b -= scroll
        if b < 0 or t > ch:
            continue
        i = it['idx']
        row = it['row']
        selectable = row.get('selectable', True)
        selected = bool(selectable and st.get('sel') is not None and row.get('key') == st.get('sel'))
        if selected:
            fill, border, bw = COL_ACCENT2, COL_ACCENT, 2
        elif i == st['hover']:
            fill, border, bw = COL_CARD2, rgb(206, 216, 238), 1
        else:
            fill, border, bw = COL_CARD, COL_LINE, 1
        draw_pill(hdc, l, t, r, b, fill, border, 24)
        accent = row.get('accent')
        if accent:
            br = gdi32.CreateSolidBrush(accent)
            _fill_rect(hdc, l + 1, t + 10, l + 5, b - 10, br)
            gdi32.DeleteObject(br)
        if row.get('avatar'):
            draw_avatar(hdc, row['avatar'], CL_PAD, t + CL_PAD_Y, g=g)
        x = it['text_x']
        tw = it['text_w']
        ty = t + CL_PAD_Y
        if it['th']:
            gdi32.SetTextColor(hdc, COL_TXT)
            of = gdi32.SelectObject(hdc, FONT_BOLD)
            tr = RECT(x, ty, x + tw, ty + it['th'] + 2)
            user32.DrawTextW(hdc, row.get('title', ''), -1, ctypes.byref(tr), DT_WORDBREAK | DT_NOPREFIX)
            gdi32.SelectObject(hdc, of)
            ty += it['th'] + 2
        if it['bh']:
            gdi32.SetTextColor(hdc, COL_TXT)
            of = gdi32.SelectObject(hdc, FONT)
            br2 = RECT(x, ty, x + tw, ty + it['bh'] + 2)
            user32.DrawTextW(hdc, row.get('body', ''), -1, ctypes.byref(br2), DT_WORDBREAK | DT_NOPREFIX)
            gdi32.SelectObject(hdc, of)
            ty += it['bh'] + 2
        if it['dh']:
            gdi32.SetTextColor(hdc, COL_SUB)
            of = gdi32.SelectObject(hdc, FONT_SMALL)
            dr = RECT(x, ty + 2, x + tw, ty + 2 + it['dh'] + 2)
            user32.DrawTextW(hdc, row.get('desc', ''), -1, ctypes.byref(dr), DT_WORDBREAK | DT_NOPREFIX)
            gdi32.SelectObject(hdc, of)
        if it['meta_rect']:
            ml, mt, mr, mb = it['meta_rect']
            gdi32.SetTextColor(hdc, COL_SUB)
            of = gdi32.SelectObject(hdc, FONT_SMALL)
            rr = RECT(ml - 60, mt - scroll, mr, mb - scroll)
            user32.DrawTextW(hdc, row.get('meta', ''), -1, ctypes.byref(rr),
                             DT_RIGHT | DT_SINGLELINE | DT_NOPREFIX)
            gdi32.SelectObject(hdc, of)
        if it['badge_rect']:
            bl, bt, brr, bb = it['badge_rect']
            badge = row.get('badge')
            if badge:
                bt -= scroll
                bb -= scroll
                draw_pill(hdc, bl, bt, brr, bb, badge[2], badge[2], 16)
                gdi32.SetTextColor(hdc, badge[1])
                of = gdi32.SelectObject(hdc, FONT_SMALL)
                rr = RECT(bl, bt, brr, bb)
                user32.DrawTextW(hdc, badge[0], -1, ctypes.byref(rr),
                                 DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
                gdi32.SelectObject(hdc, of)
        for (al, at, arr, ab), key, style, text in it['act_rects']:
            at -= scroll
            ab -= scroll
            hot = (st.get('hot') == (i, key))
            fc, bc = act_pill_colors(style, hot)
            draw_pill(hdc, al, at, arr, ab, fc, bc, 14)
            gdi32.SetTextColor(hdc, act_pill_text(style, hot))
            of = gdi32.SelectObject(hdc, FONT_BOLD if style == 'primary' else FONT)
            rr = RECT(al, at, arr, ab)
            user32.DrawTextW(hdc, text, -1, ctypes.byref(rr),
                             DT_CENTER | DT_VCENTER | DT_SINGLELINE | DT_NOPREFIX)
            gdi32.SelectObject(hdc, of)
    if g:
        gdiplus.GdipDeleteGraphics(g)
    db_blit(hdc0, mem, bmp, old_bmp, cw, ch)
    user32.EndPaint(hwnd, ctypes.byref(ps))


def cl_hit_action(st, x, y):
    for it in st['layout']:
        for rect, key, style, text in it['act_rects']:
            l, t, r, b = rect
            t -= st['scroll']
            b -= st['scroll']
            if l <= x < r and t <= y < b:
                return it['idx'], key
    return None


def cl_row_at(st, x, y):
    yy = y + st['scroll']
    for it in st['layout']:
        l, t, r, b = it['rect']
        if l <= x < r and t <= yy < b:
            return it['idx']
    return -1


def cl_scroll_to_bottom(hwnd):
    st = cl_state(hwnd)
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    cl_layout(hwnd, rc.right)
    page = max(1, rc.bottom - rc.top)
    st['scroll'] = max(0, st['content_h'] - page)
    cl_sync_scroll(hwnd, rc.right)
    user32.InvalidateRect(hwnd, None, False)


@WNDPROC
def clist_proc(hwnd, message, wparam, lparam):
    st = cl_state(hwnd)
    if message == WM_PAINT:
        try:
            cl_paint(hwnd)
        except Exception as ex:
            log_status('绘制列表出错：%s' % ex)
            ps = PAINTSTRUCT()
            hdc = user32.BeginPaint(hwnd, ctypes.byref(ps))
            user32.EndPaint(hwnd, ctypes.byref(ps))
        return 0
    if message == WM_ERASEBKGND:
        return 1          # 双缓冲整幅重绘，跳过系统擦底色以避免鼠标移动时闪烁
    if message == WM_SIZE:
        try:
            rc = RECT()
            user32.GetClientRect(hwnd, ctypes.byref(rc))
            cl_sync_scroll(hwnd, rc.right)
        except Exception:
            pass
        user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_LBUTTONDOWN:
        x, y = _lp_xy(lparam)
        hit = cl_hit_action(st, x, y)
        if hit:
            st['pressed'] = hit
            user32.SetCapture(hwnd)
        return 0
    if message == WM_LBUTTONUP:
        x, y = _lp_xy(lparam)
        pressed = st.get('pressed')
        if pressed:
            st['pressed'] = None
            try:
                user32.ReleaseCapture()
            except Exception:
                pass
            hit = cl_hit_action(st, x, y)
            if hit and hit == pressed:
                row = st['rows'][hit[0]]
                cb = st.get('on_action')
                if cb:
                    try:
                        cb(row, hit[1])
                    except Exception as ex:
                        msgbox('操作出错：%s' % ex, TITLE, MB_OK | MB_ICONERROR)
            return 0
        idx = cl_row_at(st, x, y)
        if 0 <= idx < len(st['rows']):
            row = st['rows'][idx]
            if row.get('selectable', True):
                st['sel'] = row.get('key')
                user32.InvalidateRect(hwnd, None, False)
                cb = st.get('on_pick')
                if cb:
                    try:
                        cb(row)
                    except Exception as ex:
                        msgbox('操作出错：%s' % ex, TITLE, MB_OK | MB_ICONERROR)
        return 0
    if message == WM_LBUTTONDBLCLK:
        x, y = _lp_xy(lparam)
        idx = cl_row_at(st, x, y)
        if 0 <= idx < len(st['rows']):
            cb = st.get('on_dbl')
            if cb:
                try:
                    cb(st['rows'][idx])
                except Exception as ex:
                    msgbox('操作出错：%s' % ex, TITLE, MB_OK | MB_ICONERROR)
        return 0
    if message == WM_MOUSEMOVE:
        x, y = _lp_xy(lparam)
        hit = cl_hit_action(st, x, y)
        hot = hit if hit else None
        idx = -1 if hit else cl_row_at(st, x, y)
        if hot != st.get('hot') or idx != st.get('hover'):
            st['hot'] = hot
            st['hover'] = idx
            user32.InvalidateRect(hwnd, None, False)
        if not st.get('tracking'):
            tme = TRACKMOUSEEVENT()
            tme.cbSize = ctypes.sizeof(TRACKMOUSEEVENT)
            tme.dwFlags = 0x00000002
            tme.hwndTrack = hwnd
            user32.TrackMouseEvent(ctypes.byref(tme))
            st['tracking'] = True
        return 0
    if message == WM_MOUSELEAVE:
        st['tracking'] = False
        if st.get('hot') or st.get('hover', -1) != -1:
            st['hot'] = None
            st['hover'] = -1
            user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_MOUSEWHEEL:
        delta = ctypes.c_short((wparam >> 16) & 0xFFFF).value
        rc = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(rc))
        page, max_scroll = cl_sync_scroll(hwnd, rc.right)
        st['scroll'] = max(0, min(max_scroll, st['scroll'] - int(delta / 120.0 * 90)))
        cl_sync_scroll(hwnd, rc.right)
        user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_VSCROLL:
        code = wparam & 0xFFFF
        rc = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(rc))
        page, max_scroll = cl_sync_scroll(hwnd, rc.right)
        cur = st['scroll']
        if code == SB_LINEUP:
            new = cur - 48
        elif code == SB_LINEDOWN:
            new = cur + 48
        elif code == SB_PAGEUP:
            new = cur - page
        elif code == SB_PAGEDOWN:
            new = cur + page
        elif code in (SB_THUMBTRACK, SB_THUMBPOSITION):
            si = SCROLLINFO()
            si.cbSize = ctypes.sizeof(SCROLLINFO)
            si.fMask = SIF_TRACKPOS
            user32.GetScrollInfo(hwnd, SB_VERT, ctypes.byref(si))
            new = si.nTrackPos
        elif code == SB_TOP:
            new = 0
        elif code == SB_BOTTOM:
            new = max_scroll
        else:
            new = cur
        st['scroll'] = max(0, min(max_scroll, new))
        cl_sync_scroll(hwnd, rc.right)
        user32.InvalidateRect(hwnd, None, False)
        return 0
    if message == WM_DESTROY:
        CL.pop(hwnd, None)
        return 0
    return user32.DefWindowProcW(hwnd, message, wparam, lparam)


def cl_make(parent, cid, view):
    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.style = 0x000B
    wc.hInstance = kernel32.GetModuleHandleW(None)
    wc.lpfnWndProc = clist_proc
    wc.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    wc.hbrBackground = CARD_BRUSH
    wc.lpszClassName = 'PhoneShareCardList'
    user32.RegisterClassExW(ctypes.byref(wc))
    h = user32.CreateWindowExW(0, 'PhoneShareCardList', '',
                               WS_CHILD | WS_VISIBLE | WS_VSCROLL | WS_TABSTOP,
                               0, 0, 400, 200, parent, cid, wc.hInstance, None)
    cl_state(h)
    return reg(view, h)


def cl_set(hwnd, rows, on_action=None, on_pick=None, on_dbl=None, sel=None,
           empty=None, keep_scroll=False):
    st = cl_state(hwnd)
    st['rows'] = list(rows or [])
    st['on_action'] = on_action
    st['on_pick'] = on_pick
    st['on_dbl'] = on_dbl
    if empty is not None:
        st['empty'] = empty
    st['sel'] = sel
    st['hover'] = -1
    st['hot'] = None
    st['pressed'] = None
    if not keep_scroll:
        st['scroll'] = 0
    rc = RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rc))
    cl_sync_scroll(hwnd, rc.right)
    user32.InvalidateRect(hwnd, None, False)


# ---------- 控件注册与布局 ----------
def reg(view, hwnd):
    STATE['reg'].setdefault(view, []).append(hwnd)
    return hwnd


def btn(parent, text, cid, view, style='default'):
    h = make_ctrl('Button', text, BS_OWNERDRAW | WS_TABSTOP, 0, 0, 80, 32, parent, cid)
    if FONT:
        user32.SendMessageW(h, WM_SETFONT, FONT, 1)
    if view != 'nav':
        B_STYLE[cid] = style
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
    # 左侧导航（网页风格侧边栏）
    STATE['nav'] = []
    for text, cid in NAV:
        h = btn(hwnd, text, cid, 'nav')
        STATE['nav'].append((cid, h, text))

    # 侧边栏底部常驻：登录人选择（左） + 系统设置齿轮（右）
    btn(hwnd, '管理员', CID_USER_BTN, 'chrome')
    btn(hwnd, '', CID_SYS_GEAR, 'chrome')

    # 文件视图：顶部工具栏只放全局动作；选中项相关动作由 update_file_toolbar 按需显示
    for text, cid, style in [
            ('上传', CID_UPLOAD, 'primary'), ('新建文件夹', CID_MKDIR, 'default'),
            ('打开', CID_OPEN, 'default'), ('下载', CID_DOWNLOAD, 'default'),
            ('打包下载', CID_ZIP, 'default'), ('重命名', CID_RENAME, 'default'),
            ('删除', CID_DELETE, 'danger'), ('还原', CID_RESTORE, 'default'),
            ('彻底删除', CID_PURGE, 'danger'), ('全选', CID_ALL, 'default'),
            ('搜索', CID_SEARCH, 'default'), ('回收站', CID_RECYCLE, 'default'),
            ('刷新', CID_REFRESH, 'default')]:
        btn(hwnd, text, cid, 'files', style)
    btn(hwnd, '↑ 上一级', CID_UPBAR, 'files')
    edit(hwnd, '', CID_ADDR, 'files', ES_AUTOHSCROLL)
    STATE['grid'] = reg('files', make_grid(hwnd, CID_LIST))

    # 分享视图：每一行右侧带该行自己的操作；右侧为二维码面板
    h = label(hwnd, '分享与访问', 'share', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    btn(hwnd, '刷新', CID_S_REFRESH, 'share')
    cl_make(hwnd, CID_S_INFO, 'share')
    reg('share', make_ctrl('Static', '', SS_OWNERDRAW, 0, 0, 180, 180, hwnd, CID_S_QRIMG))
    label(hwnd, '扫码打开分享页', 'share', CID_S_QRLBL)
    btn(hwnd, '保存图片', CID_S_QR, 'share')
    btn(hwnd, '刷新二维码', CID_S_QRREF, 'share')

    # 通知视图：每条删除申请后面直接带「允许删除 / 拒绝删除」
    h = label(hwnd, '通知与删除申请', 'notice', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    btn(hwnd, '标记已看', CID_N_SEEN, 'notice')
    btn(hwnd, '刷新', CID_N_REFRESH, 'notice')
    cl_make(hwnd, CID_N_LIST, 'notice')

    # 群聊视图：左侧会话列表（每个会话独立配色），右侧消息流，输入框旁带发送按钮
    h = label(hwnd, '会话', 'chat', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    btn(hwnd, '新建群', CID_C_GRPADD, 'chat')
    btn(hwnd, '刷新', CID_C_REFRESH, 'chat')
    cl_make(hwnd, CID_C_SCOPE, 'chat')
    reg('chat', make_ctrl('Static', '', SS_OWNERDRAW, 0, 0, 300, 32, hwnd, CID_C_TITLE))
    btn(hwnd, '重命名', CID_C_GRPRENAME, 'chat')
    btn(hwnd, '加成员', CID_C_MEMADD, 'chat')
    btn(hwnd, '解散', CID_C_GRPDEL, 'chat')
    btn(hwnd, '清空全部', CID_C_CLEAR, 'chat')
    cl_make(hwnd, CID_C_MSG, 'chat')
    edit(hwnd, '', CID_C_INPUT, 'chat', ES_MULTILINE | ES_WANTRETURN | WS_VSCROLL)
    btn(hwnd, '发送', CID_C_SEND, 'chat', 'primary')
    btn(hwnd, '发图片/视频', CID_C_IMG, 'chat')

    # 账号视图：账号与权限 / 登录设备 / 后台操作记录
    btn(hwnd, '自定义账号', CID_D_NEW, 'devices', 'primary')
    btn(hwnd, '一键临时账号', CID_D_TEMP, 'devices', 'default')
    btn(hwnd, '刷新', CID_D_REFRESH, 'devices', 'default')
    h = label(hwnd, '账号与权限', 'devices', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    cl_make(hwnd, CID_D_ACC, 'devices')
    h = label(hwnd, '登录设备记录', 'devices', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    cl_make(hwnd, CID_D_LOGIN, 'devices')
    h = label(hwnd, '后台操作记录', 'devices', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    cl_make(hwnd, CID_D_AUDIT, 'devices')

    # 版本更新视图
    for text, cid, style in [('刷新', CID_A_USAGE, 'default'),
                             ('打开项目主页', CID_A_HOME, 'primary'),
                             ('检查更新', CID_A_CHECK, 'default')]:
        btn(hwnd, text, cid, 'about', style)
    edit(hwnd, '', CID_A_INFO, 'about', ES_MULTILINE | ES_READONLY | WS_VSCROLL)

    # 后台设置视图：每项设置右侧直接带对应操作
    h = label(hwnd, '后台设置', 'admin', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    btn(hwnd, '刷新', CID_M_REFRESH, 'admin')
    cl_make(hwnd, CID_M_INFO, 'admin')

    # 系统设置视图（齿轮进入）：软件级设置
    h = label(hwnd, '系统设置', 'system', 0)
    if FONT_BOLD:
        user32.SendMessageW(h, WM_SETFONT, FONT_BOLD, 1)
    btn(hwnd, '刷新', CID_SYS_REFRESH, 'system')
    cl_make(hwnd, CID_SYS_INFO, 'system')

    # 公共状态栏
    st = make_ctrl('Static', '准备就绪', SS_LEFT, 10, 600, 1200, 24, hwnd, CID_STATUS)
    if FONT_SMALL:
        user32.SendMessageW(st, WM_SETFONT, FONT_SMALL, 1)
    STATE['status_hwnd'] = st


SB_W = 204            # 侧边栏宽（对齐网页 --navw）
BTN_H = 36
BTN_GAP = 6
CONV_W = 280          # 群聊左侧会话列宽

# 各视图内容卡片头部（右对齐）的操作按钮
HEADER_BTNS = {
    'share': [CID_S_REFRESH],
    'notice': [CID_N_SEEN, CID_N_REFRESH],
    'admin': [CID_M_REFRESH],
    'system': [CID_SYS_REFRESH],
    'chat': [CID_C_GRPRENAME, CID_C_MEMADD, CID_C_GRPDEL, CID_C_CLEAR],
}


def relayout(hwnd):
    r = RECT()
    if not user32.GetClientRect(hwnd, ctypes.byref(r)):
        return
    cw, ch = r.right - r.left, r.bottom - r.top
    if cw < 520 or ch < 320:
        return
    # 侧边栏导航（竖排）
    ny = 86
    for cid, h, text in STATE['nav']:
        user32.MoveWindow(h, 10, ny, SB_W - 20, 40, True)
        ny += 44
    ub = user32.GetDlgItem(hwnd, CID_USER_BTN)
    if ub:
        user32.MoveWindow(ub, 10, ch - 92, SB_W - 56, 40, True)
    gbf = user32.GetDlgItem(hwnd, CID_SYS_GEAR)
    if gbf:
        user32.MoveWindow(gbf, SB_W - 46, ch - 90, 36, 36, True)
    view = STATE['view']
    header_cids = HEADER_BTNS.get(view, [])
    # 顶部工具栏：排列当前视图可见按钮，超宽自动换行（头部按钮与布局特例除外）
    bx, by = SB_W + 22, 22
    wrap_x = SB_W + 22
    row_right = cw - 12 - 16
    rows = 0
    for h in STATE['reg'].get(view, []):
        if get_class(h) != 'Button' or not user32.IsWindowVisible(h):
            continue
        cid = int(user32.GetDlgCtrlID(h))
        if cid == CID_UPBAR or cid in header_cids or view == 'chat':
            continue
        if view == 'share' and cid in (CID_S_QR, CID_S_QRREF):
            continue
        txt = get_text(h)
        bw = button_width(txt, 30, 78)
        if bx + bw > row_right and bx > wrap_x:
            bx = wrap_x
            by += BTN_H + BTN_GAP
            rows += 1
        user32.MoveWindow(h, bx, by, bw, BTN_H, True)
        bx += bw + BTN_GAP
        rows = max(rows, 1)
    if rows:
        toolbar_bottom = by + BTN_H + 14
        STATE['cards'] = {'sidebar': (0, 0, SB_W, ch),
                          'toolbar': (SB_W + 10, 12, cw - 12, toolbar_bottom),
                          'content': (SB_W + 10, toolbar_bottom + 10, cw - 12, ch - 40)}
    else:
        STATE['cards'] = {'sidebar': (0, 0, SB_W, ch),
                          'toolbar': (SB_W + 10, 12, cw - 12, 0),
                          'content': (SB_W + 10, 12, cw - 12, ch - 40)}
    cards = STATE['cards']
    cbox = cards['content']
    left = SB_W + 30
    inner = max(220, cbox[2] - left - 20)
    top = cbox[1] + 16
    head_y = cbox[1] + 14
    body_top = head_y + 38
    body_bottom = cbox[3] - 16
    # 内容卡片头部右侧按钮（从右往左排）
    hx = cbox[2] - 20
    for cid in reversed(header_cids):
        h = user32.GetDlgItem(hwnd, cid)
        if h and user32.IsWindowVisible(h):
            w = button_width(get_text(h), 26, 70)
            user32.MoveWindow(h, hx - w, head_y, w, 32, True)
            hx -= w + 8
    for h in STATE['reg'].get(view, []):
        cls = get_class(h)
        cid = int(user32.GetDlgCtrlID(h))
        if cls == 'Button':
            if view == 'files' and cid == CID_UPBAR:
                user32.MoveWindow(h, left, top, 92, 30, True)
            elif view == 'share' and cid in (CID_S_QR, CID_S_QRREF):
                qr_w = 214
                qx = cbox[2] - 20 - qr_w
                bw = (qr_w - 8) // 2
                if cid == CID_S_QR:
                    user32.MoveWindow(h, qx, body_top + qr_w + 32, bw, 34, True)
                else:
                    user32.MoveWindow(h, qx + bw + 8, body_top + qr_w + 32, bw, 34, True)
            elif view == 'chat':
                x2 = left + CONV_W + 16
                w2 = max(220, cbox[2] - 20 - x2)
                msg_bottom = body_bottom - 104
                send_w = 132
                if cid == CID_C_GRPADD:
                    user32.MoveWindow(h, left + 58, head_y - 2, 92, 34, True)
                elif cid == CID_C_REFRESH:
                    user32.MoveWindow(h, left + CONV_W - 80, head_y - 2, 80, 34, True)
                elif cid == CID_C_SEND:
                    user32.MoveWindow(h, x2 + w2 - send_w, msg_bottom + 10, send_w, 40, True)
                elif cid == CID_C_IMG:
                    user32.MoveWindow(h, x2 + w2 - send_w, msg_bottom + 56, send_w, 40, True)
            continue
        if view == 'files':
            if cid == CID_ADDR:
                user32.MoveWindow(h, left + 98, top, max(120, inner - 98), 30, True)
            elif cid == CID_LIST:
                user32.MoveWindow(h, left, top + 40, inner, max(80, body_bottom - (top + 40)), True)
        elif view == 'share':
            qr_w = 214
            qx = cbox[2] - 20 - qr_w
            rows_h = max(80, body_bottom - body_top)
            if cls == 'Static' and cid == 0:
                user32.MoveWindow(h, left, head_y, max(80, hx - left - 10), 32, True)
            elif cid == CID_S_INFO:
                user32.MoveWindow(h, left, body_top, max(240, qx - left - 20), rows_h, True)
            elif cid == CID_S_QRIMG:
                user32.MoveWindow(h, qx, body_top, qr_w, qr_w, True)
            elif cid == CID_S_QRLBL:
                user32.MoveWindow(h, qx, body_top + qr_w + 4, qr_w, 22, True)
            elif cid in (CID_S_QR, CID_S_QRREF):
                bw = (qr_w - 8) // 2
                if cid == CID_S_QR:
                    user32.MoveWindow(h, qx, body_top + qr_w + 32, bw, 34, True)
                else:
                    user32.MoveWindow(h, qx + bw + 8, body_top + qr_w + 32, bw, 34, True)
        elif view == 'notice':
            if cls == 'Static' and cid == 0:
                user32.MoveWindow(h, left, head_y, max(80, hx - left - 10), 32, True)
            elif cid == CID_N_LIST:
                user32.MoveWindow(h, left, body_top, inner, max(80, body_bottom - body_top), True)
        elif view == 'admin':
            if cls == 'Static' and cid == 0:
                user32.MoveWindow(h, left, head_y, max(80, hx - left - 10), 32, True)
            elif cid == CID_M_INFO:
                user32.MoveWindow(h, left, body_top, inner, max(80, body_bottom - body_top), True)
        elif view == 'system':
            if cls == 'Static' and cid == 0:
                user32.MoveWindow(h, left, head_y, max(80, hx - left - 10), 32, True)
            elif cid == CID_SYS_INFO:
                user32.MoveWindow(h, left, body_top, inner, max(80, body_bottom - body_top), True)
        elif view == 'chat':
            x2 = left + CONV_W + 16
            w2 = max(220, cbox[2] - 20 - x2)
            msg_bottom = body_bottom - 104
            send_w = 132
            if cls == 'Static' and cid == 0:
                user32.MoveWindow(h, left, head_y - 2, 56, 34, True)
            elif cid == CID_C_TITLE:
                user32.MoveWindow(h, x2, head_y, max(120, hx - x2 - 8), 32, True)
            elif cid == CID_C_SCOPE:
                user32.MoveWindow(h, left, body_top, CONV_W, max(80, body_bottom - body_top), True)
            elif cid == CID_C_MSG:
                user32.MoveWindow(h, x2, body_top, w2, max(80, msg_bottom - body_top), True)
            elif cid == CID_C_INPUT:
                user32.MoveWindow(h, x2, msg_bottom + 10, max(120, w2 - send_w - 10), 86, True)
            elif cid == CID_C_SEND:
                user32.MoveWindow(h, x2 + w2 - send_w, msg_bottom + 10, send_w, 40, True)
            elif cid == CID_C_IMG:
                user32.MoveWindow(h, x2 + w2 - send_w, msg_bottom + 56, send_w, 40, True)
        elif view == 'devices':
            total = max(240, body_bottom - body_top)
            h1 = int(total * 0.46)
            h2 = int(total * 0.27)
            h3 = max(80, total - h1 - h2 - 72)
            y1 = body_top
            y2 = y1 + h1 + 36
            y3 = y2 + h2 + 36
            if cls == 'Static':
                all_st = [x for x in STATE['reg']['devices'] if get_class(x) == 'Static']
                pos = all_st.index(h) if h in all_st else 0
                yy = (y1, y2, y3)[min(pos, 2)]
                user32.MoveWindow(h, left, yy, inner, 24, True)
            elif cid == CID_D_ACC:
                user32.MoveWindow(h, left, y1 + 28, inner, h1, True)
            elif cid == CID_D_LOGIN:
                user32.MoveWindow(h, left, y2 + 28, inner, h2, True)
            elif cid == CID_D_AUDIT:
                user32.MoveWindow(h, left, y3 + 28, inner, h3, True)
        elif view in ('about', 'admin'):
            cid_edit = CID_A_INFO if view == 'about' else CID_M_INFO
            if view == 'about' and cid == cid_edit:
                user32.MoveWindow(h, left, top, inner, max(80, body_bottom - top), True)
    if STATE.get('status_hwnd'):
        user32.MoveWindow(STATE['status_hwnd'], SB_W + 14, ch - 32, cw - SB_W - 28, 24, True)


def get_class(hwnd):
    buf = ctypes.create_unicode_buffer(64)
    user32.GetClassNameW(hwnd, buf, 64)
    return buf.value


def switch_view(view, load=True):
    STATE['view'] = view
    STATE['active'] = view
    for name, hs in STATE['reg'].items():
        if name in ('nav', 'chrome'):
            continue
        for h in hs:
            user32.ShowWindow(h, SW_SHOW if name == view else SW_HIDE)
    apply_permissions()
    for cid, h, text in STATE['nav']:
        set_text(h, text)
        user32.InvalidateRect(h, None, True)
    gb = user32.GetDlgItem(STATE['hwnd'], CID_SYS_GEAR) if STATE.get('hwnd') else None
    if gb:
        user32.InvalidateRect(gb, None, True)
    if view == 'files':
        update_file_toolbar()
    relayout(STATE['hwnd'])
    user32.InvalidateRect(STATE['hwnd'], None, True)
    if not load:
        return
    loader = {'files': lambda: load_dir(STATE['cur']),
              'share': load_share, 'notice': load_notice, 'chat': load_chat,
              'devices': load_devices, 'about': load_about, 'admin': load_admin,
              'system': load_system}.get(view)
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
        r = RECT()
        user32.GetClientRect(hwnd, ctypes.byref(r))
        try:
            paint_chrome(hdc, r.right - r.left, r.bottom - r.top)
        except Exception:
            user32.FillRect(hdc, ctypes.byref(ps.rcPaint), BG_BRUSH)
        user32.EndPaint(hwnd, ctypes.byref(ps))
        return 0

    if message == SP_DRAWITEM:
        try:
            dis = ctypes.cast(lparam, ctypes.POINTER(DRAWITEMSTRUCT)).contents
            if dis.CtlType == ODT_BUTTON:
                draw_button(dis)
            elif dis.CtlType == ODT_STATIC and int(dis.CtlID) == CID_S_QRIMG:
                draw_qr(dis)
            elif dis.CtlType == ODT_STATIC and int(dis.CtlID) == CID_C_TITLE:
                draw_chat_title(dis)
        except Exception as ex:
            log_status('绘制按钮出错：%s' % ex)
        return 1

    if message == SP_CTLCOLORSTATIC:
        hdc = wparam
        if lparam == STATE.get('status_hwnd'):
            gdi32.SetTextColor(hdc, COL_SUB)
            gdi32.SetBkColor(hdc, COL_BG)
            return BG_BRUSH
        gdi32.SetTextColor(hdc, COL_TXT)
        gdi32.SetBkColor(hdc, COL_CARD)
        return CARD_BRUSH

    if message == WM_COMMAND:
        cid = wparam & 0xFFFF
        code = (wparam >> 16) & 0xFFFF
        if cid in VIEW_OF_NAV:
            switch_view(VIEW_OF_NAV[cid])
            return 0
        handlers = {
            CID_UPLOAD: do_upload, CID_MKDIR: do_mkdir,
            CID_DOWNLOAD: lambda: do_download(False), CID_OPEN: do_open_selected,
            CID_RENAME: do_rename, CID_DELETE: do_delete,
            CID_SEARCH: do_search, CID_RECYCLE: load_deleted,
            CID_UP: go_up, CID_UPBAR: go_up,
            CID_RESTORE: do_restore, CID_PURGE: do_purge, CID_ZIP: do_zip,
            CID_REFRESH: lambda: load_deleted() if STATE['file_mode'] == 'recycle' else load_dir(STATE['cur']),
            CID_ALL: select_all_list,
            CID_S_COPY: share_copy_addr, CID_S_QR: share_save_qr,
            CID_S_QRREF: share_refresh_qr_click,
            CID_S_GENPWD: share_generate_pwd, CID_S_COPYPWD: share_copy_pwd,
            CID_S_WEB: lambda: os.startfile(STATE['base'] + '/'),
            CID_S_SMB: share_smb_toggle, CID_S_REFRESH: load_share,
            CID_N_APPROVE: lambda: notice_delreq('approve'),
            CID_N_REJECT: lambda: notice_delreq('reject'),
            CID_N_SEEN: load_notice, CID_N_REFRESH: load_notice,
            CID_C_SEND: chat_send, CID_C_REFRESH: load_chat,
            CID_C_GRPADD: lambda: chat_group_action('add'),
            CID_C_GRPRENAME: lambda: chat_group_action('rename'),
            CID_C_GRPDEL: lambda: chat_group_action('del'),
            CID_C_MEMADD: lambda: chat_group_action('member'),
            CID_C_IMG: chat_send_media,
            CID_C_CLEAR: chat_clear,
            CID_D_NEW: admin_account_add,
            CID_D_TEMP: admin_account_temp,
            CID_D_APPROVE: lambda: device_action('approve'),
            CID_D_DENY: lambda: device_action('remove'),
            CID_D_NOTE: lambda: device_action('note'),
            CID_D_PIN: lambda: device_action('pin'),
            CID_D_STRICT: device_strict,
            CID_D_UNBAN: lambda: ban_action('unban'),
            CID_D_BAN: lambda: ban_action('ban'),
            CID_D_REFRESH: load_devices,
            CID_A_USAGE: load_about, CID_A_HOME: about_home,
            CID_A_CHECK: lambda: check_update_async(manual=True),
            CID_M_PW: lambda: admin_change_pw('口令码'),
            CID_M_BANCFG: admin_bancfg, CID_M_LOCK: admin_lock,
            CID_M_UNLOCK: admin_unlock, CID_M_CACHE: admin_clear_cache,
            CID_M_DIAG: admin_diag, CID_M_REFRESH: load_admin,
            CID_USER_BTN: user_menu, CID_SYS_GEAR: lambda: switch_view('system'),
            CID_SYS_REFRESH: load_system,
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

    if message == WM_DROPFILES:
        try:
            do_drop_files(wparam)
        except Exception as ex:
            msgbox('拖拽上传出错：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
        return 0

    if message == WM_NOTIFY:
        try:
            hdr = ctypes.cast(lparam, ctypes.POINTER(NMHDR)).contents
        except Exception:
            return 0
        if hdr.idFrom == CID_LIST and hdr.code == SP_RCLICK:
            try:
                file_context_menu()
            except Exception as ex:
                msgbox('菜单出错：%s' % ex, TITLE, MB_OK | MB_ICONWARNING)
            return 0
        if hdr.idFrom == CID_LIST and hdr.code == NM_DBLCLK:
            do_file_double_click()
            return 0
        return 0

    if message == WM_INPUT_DONE:
        return 0

    if message == WM_CLOSE:
        try:
            handle_close(hwnd)
        except Exception as ex:
            log_status('关闭处理出错：%s' % ex)
            user32.DestroyWindow(hwnd)
        return 0

    if message == WM_DESTROY:
        user32.PostQuitMessage(0)
        return 0

    return user32.DefWindowProcW(hwnd, message, wparam, lparam)


def main():
    # 单实例：已有主窗口时直接切到前台，避免重复开窗
    old = user32.FindWindowW('PhoneShareNativeMain', None)
    if old:
        user32.ShowWindow(old, SW_RESTORE)
        user32.SetForegroundWindow(old)
        return 0
    STATE['devid'] = load_devid()
    load_prefs()
    detect_base(sys.argv)
    wc = WNDCLASSEXW()
    wc.cbSize = ctypes.sizeof(WNDCLASSEXW)
    wc.hInstance = kernel32.GetModuleHandleW(None)
    wc.lpfnWndProc = main_proc
    wc.hCursor = user32.LoadCursorW(None, wintypes.LPCWSTR(IDC_ARROW))
    wc.hbrBackground = BG_BRUSH
    wc.lpszClassName = 'PhoneShareNativeMain'
    wc.hIcon = app_icon_handle()
    wc.hIconSm = wc.hIcon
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
    if PREFS.get('update_check', True):
        check_update_async()
    enable_drop_tree(hwnd)
    user32.SetForegroundWindow(hwnd)

    m = MSG()
    while user32.GetMessageW(ctypes.byref(m), None, 0, 0) > 0:
        user32.TranslateMessage(ctypes.byref(m))
        user32.DispatchMessageW(ctypes.byref(m))
    return 0


if __name__ == '__main__':
    sys.exit(main())
