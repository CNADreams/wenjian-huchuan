#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手机互传 桌面版 v7.0 —— 启动器
职责：拉起本地服务 / 用默认浏览器打开界面 / 系统托盘 / 开机自启
不依赖 WebView2，避免假死。
"""

import os
import sys
import json
import time
import socket
import shutil
import subprocess
import threading  # 托盘提醒与守护线程共用，必须在 main 各分支之前可用
import ctypes
from ctypes import wintypes

APP = '手机互传'
VER = '11.0.1'
CFG_DIR = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), APP)
CFG_FILE = os.path.join(CFG_DIR, 'desktop.json')
SERVICE_EXE = 'pstool-service.exe'
SERVICE_SRC = os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__))), SERVICE_EXE)
DESKTOP_APP_EXE = 'desktop_app.exe'
DESKTOP_APP_SRC = os.path.join(getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__))), DESKTOP_APP_EXE)
NOTIFY_STATE_FILE = os.path.join(CFG_DIR, '.notify_seq')


def app_dir():
    return os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))


def load_cfg():
    try:
        with open(CFG_FILE, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}


def save_cfg(c):
    os.makedirs(CFG_DIR, exist_ok=True)
    with open(CFG_FILE, 'w', encoding='utf-8') as f:
        json.dump(c, f, ensure_ascii=False, indent=2)


def spawn_service(service, port, share, env):
    """统一的服务启动入口：所有拉起都走这里，保证参数/环境一致。"""
    return subprocess.Popen([service, str(port), share], env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def guard_service(holder, service, share, env, stopping):
    """服务守护：每 2 秒探测端口，服务不在了就自动重启，保证后台不中断。
       用「端口能否连上」判断，比看进程对象可靠（PyInstaller 父进程会残留）。
       holder = [proc, port]；退出托盘时 stopping=True，不再拉起。"""
    while not stopping.is_set():
        time.sleep(2)
        if stopping.is_set():
            return
        port = holder[1]
        # 端口能连上 = 服务还活着
        try:
            s = socket.create_connection(('127.0.0.1', port), timeout=0.4)
            s.close()
            continue
        except OSError:
            pass
        # 端口连不上：优先原端口重启；被占用才顺延
        try:
            probe = socket.socket()
            try:
                probe.bind(('0.0.0.0', port))
                probe.close()
                new_port = port
            except OSError:
                probe.close()
                new_port = free_port(port)
            np = spawn_service(service, new_port, share, env)
            holder[0] = np
            # 等服务真正起来
            for _ in range(20):
                time.sleep(0.3)
                if stopping.is_set():
                    return
                try:
                    s = socket.create_connection(('127.0.0.1', new_port), timeout=0.3)
                    s.close()
                    break
                except OSError:
                    continue
            holder[1] = new_port
            cfgx = load_cfg()
            if cfgx.get('port') != new_port:
                cfgx['port'] = new_port
                save_cfg(cfgx)
            try:
                msg = time.strftime('[%Y-%m-%d %H:%M:%S]') + ' 服务意外退出，已自动重启（端口 %d）\n' % new_port
                with open(os.path.join(CFG_DIR, 'guard.log'), 'a', encoding='utf-8') as f:
                    f.write(msg)
            except OSError:
                pass
        except Exception:
            pass


def free_port(start=8080):
    """按服务实际绑定方式（0.0.0.0）探测空闲端口，避免误判。"""
    for p in range(start, start + 60):
        s = socket.socket()
        try:
            s.bind(('0.0.0.0', p))
            s.close()
            return p
        except OSError:
            s.close()
    return start + 1000


def ensure_service():
    dst = os.path.join(CFG_DIR, SERVICE_EXE)
    try:
        os.makedirs(CFG_DIR, exist_ok=True)
        if not os.path.isfile(dst) and os.path.isfile(SERVICE_SRC):
            shutil.copy2(SERVICE_SRC, dst)
        elif os.path.isfile(SERVICE_SRC) and os.path.getsize(SERVICE_SRC) != os.path.getsize(dst):
            shutil.copy2(SERVICE_SRC, dst)
    except OSError:
        local = os.path.join(app_dir(), SERVICE_EXE)
        return local if os.path.isfile(local) else SERVICE_SRC
    return dst


def shared_session_key(settings_file):
    """返回与共享配置同目录的签名密钥；没有就先建一个，保证两端 Cookie 通用。"""
    key = os.path.join(os.path.dirname(settings_file), '.session_key')
    try:
        if not os.path.isfile(key) or os.path.getsize(key) != 32:
            with open(key, 'wb') as f:
                f.write(os.urandom(32))
    except OSError:
        return ''
    return key


def shared_root(settings_file):
    """返回网页版的共享文件夹（share_dir.txt），让两端看到同一份文件。"""
    cfg = os.path.join(os.path.dirname(settings_file), 'share_dir.txt')
    try:
        with open(cfg, encoding='utf-8-sig') as f:
            v = f.read().strip()
        if v and os.path.isdir(v):
            return v
    except OSError:
        pass
    return ''


def shared_settings_file():
    """找到网页版那份 后台设置.txt，让桌面版和它共用同一个口令源。
       找不到（没装网页版）就返回空，桌面版继续用自己的配置。"""
    explicit = (os.environ.get('PS_SHARED_SETTINGS') or '').strip()
    if explicit and os.path.isfile(explicit):
        return explicit
    roots = []
    inst = app_dir()
    roots.append(os.path.join(os.path.dirname(inst), '程序'))
    roots.append(os.path.join(inst, '程序'))
    for drv in ('C', 'D', 'E', 'F'):
        roots.append(drv + ':\\手机互传\\程序')
    roots.append(os.path.join(os.path.expanduser('~'), '手机互传', '程序'))
    for r in roots:
        p = os.path.join(r, '后台设置.txt')
        try:
            with open(p, encoding='utf-8-sig') as f:
                head = f.read(4096)
            if '口令码' in head:
                return p
        except OSError:
            pass
    return ''


def set_autostart(on):
    try:
        import winreg
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                             r'Software\Microsoft\Windows\CurrentVersion\Run', 0, winreg.KEY_SET_VALUE)
        if on:
            winreg.SetValueEx(key, APP, 0, winreg.REG_SZ,
                              '"%s" --background' % os.path.join(app_dir(), APP + '.exe'))
        else:
            try:
                winreg.DeleteValue(key, APP)
            except OSError:
                pass
        winreg.CloseKey(key)
    except Exception:
        pass


def read_admin_token(settings_file):
    """从共用的后台设置.txt 读管理员口令，仅本地读取，不出网。"""
    try:
        with open(settings_file, encoding='utf-8-sig') as f:
            for line in f:
                label, sep, value = line.strip().partition('：')
                if not sep:
                    label, sep, value = line.strip().partition(':')
                if label.strip() == '口令码' and value.strip():
                    return value.strip()
    except OSError:
        pass
    return ''


def load_notify_seq():
    try:
        with open(NOTIFY_STATE_FILE, encoding='utf-8') as f:
            return int(f.read().strip() or 0)
    except (OSError, ValueError):
        return 0


def save_notify_seq(seq):
    try:
        os.makedirs(CFG_DIR, exist_ok=True)
        with open(NOTIFY_STATE_FILE, 'w', encoding='utf-8') as f:
            f.write(str(int(seq)))
    except OSError:
        pass


def start_notify_watcher(icon, url, settings_file, stopping):
    """由 pystray 的 setup 回调启动：托盘循环已就绪，气泡可正常显示。"""
    threading.Thread(target=watch_desktop_notify,
                     args=(icon, url, settings_file, stopping),
                     daemon=True).start()


def watch_desktop_notify(icon, url, settings_file, stopping):
    """轮询本机服务的事件，用系统托盘气泡提醒新通知与新消息。
       仅请求 127.0.0.1，令牌只从本地配置读取；公网请求由服务端拒绝。
       首次启动与服务重启后只同步序号，不把历史事件全部弹出来。"""
    import urllib.request
    import urllib.parse
    seq = load_notify_seq()
    first = (seq == 0)
    while not stopping.is_set():
        try:
            token = read_admin_token(settings_file)
            if token:
                query = urllib.parse.urlencode({'since': seq, 'k': token})
                req = urllib.request.Request(url + '/api/desk_notify?' + query,
                                             headers={'User-Agent': 'PhoneShare-Tray/1.0'})
                with urllib.request.urlopen(req, timeout=3) as resp:
                    data = json.loads(resp.read().decode('utf-8-sig'))
                if data.get('ok'):
                    top = int(data.get('seq') or 0)
                    if top < seq:            # 服务端重启，序号从头开始
                        seq = 0
                        first = True
                        save_notify_seq(0)
                        continue
                    if first:                # 首次只对齐序号，不弹历史
                        seq = top
                        first = False
                        save_notify_seq(seq)
                        continue
                    new_items = [e for e in (data.get('items') or []) if e.get('seq', 0) > seq]
                    if top > seq:
                        seq = top
                        save_notify_seq(seq)   # 先记账，气泡失败也不重复弹
                    for e in reversed(new_items):
                        try:
                            icon.notify(e.get('body') or '', e.get('title') or APP)
                        except Exception:
                            pass
        except Exception:
            pass
        stopping.wait(2.5)


def tray_icon(on_show, on_open_folder, on_quit):
    import pystray
    from PIL import Image, ImageDraw
    # 与 app.ico 同一设计：蓝色渐变圆角方 + 白色双向传输箭头
    s = 256
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    grad = Image.new('RGBA', (s, s))
    gd = ImageDraw.Draw(grad)
    top, bottom = (86, 131, 255), (38, 82, 214)
    for y in range(s):
        k = y / float(s - 1)
        gd.line([(0, y), (s, y)], fill=(int(round(top[0] + (bottom[0] - top[0]) * k)),
                                        int(round(top[1] + (bottom[1] - top[1]) * k)),
                                        int(round(top[2] + (bottom[2] - top[2]) * k)), 255))
    mask = Image.new('L', (s, s), 0)
    ImageDraw.Draw(mask).rounded_rectangle((6, 6, s - 6, s - 6), radius=59, fill=255)
    img.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(img)
    w = (255, 255, 255, 255)
    d.rounded_rectangle((75, 93, 167, 115), radius=11, fill=w)
    d.polygon([(159, 73), (203, 104), (159, 135)], fill=w)
    d.rounded_rectangle((89, 141, 181, 163), radius=11, fill=w)
    d.polygon([(97, 121), (53, 152), (97, 183)], fill=w)
    img = img.resize((64, 64), Image.LANCZOS)
    menu = pystray.Menu(
        pystray.MenuItem('打开窗口', on_show, default=True),
        pystray.MenuItem('打开共享文件夹', on_open_folder),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem('退出', on_quit),
    )
    return pystray.Icon(APP, img, APP, menu)


def uninstall():
    """从添加删除程序里卸载：删除快捷方式、注册表项和程序文件，保留用户配置"""
    import winreg
    try:
        import pystray
    except Exception:
        pass
    inst = app_dir()
    for p in (os.path.join(desktop_dir() if 'desktop_dir' in globals() else os.path.join(os.path.expanduser('~'), 'Desktop'), APP + '.lnk'),):
        try:
            if os.path.isfile(p):
                os.remove(p)
        except OSError:
            pass
    sm = os.path.join(os.environ.get('APPDATA', ''), r'Microsoft\Windows\Start Menu\Programs')
    try:
        q = os.path.join(sm, APP + '.lnk')
        if os.path.isfile(q):
            os.remove(q)
    except OSError:
        pass
    for root, sub in ((r'Software\Microsoft\Windows\CurrentVersion\Uninstall', APP),
                      (r'Software\Microsoft\Windows\CurrentVersion\Run', APP)):
        try:
            k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, root, 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(k, sub)
            winreg.CloseKey(k)
        except Exception:
            pass
    try:
        bat = os.path.join(os.environ.get('TEMP', '.'), '_ps_uninstall.bat')
        with open(bat, 'w', encoding='mbcs') as f:
            f.write('@echo off\r\nping -n 2 127.0.0.1 >nul\r\n')
            for name in (APP + '.exe', SERVICE_EXE):
                f.write('del /f /q "%s" >nul 2>&1\r\n' % os.path.join(inst, name))
            f.write('del /f /q "%s" >nul 2>&1\r\n' % bat)
        subprocess.Popen(['cmd', '/c', bat], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def focus_existing_window():
    """把已经打开的应用窗口切到前台；找到返回 True。"""
    try:
        u = ctypes.windll.user32
        EnumProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
        u.EnumWindows.argtypes = [EnumProc, wintypes.LPARAM]
        u.EnumWindows.restype = wintypes.BOOL
        u.IsWindowVisible.argtypes = [wintypes.HWND]
        u.IsWindowVisible.restype = wintypes.BOOL
        u.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        u.GetWindowTextLengthW.restype = ctypes.c_int
        u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.GetWindowTextW.restype = ctypes.c_int
        u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.GetClassNameW.restype = ctypes.c_int
        u.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        u.SetForegroundWindow.argtypes = [wintypes.HWND]
        try:
            u.IsHungAppWindow.argtypes = [wintypes.HWND]
            u.IsHungAppWindow.restype = wintypes.BOOL
        except Exception:
            pass
        found = []
        def cb(h, _):
            if not u.IsWindowVisible(h):
                return True
            cls = ctypes.create_unicode_buffer(128)
            u.GetClassNameW(h, cls, 128)
            n = u.GetWindowTextLengthW(h)
            if n <= 0:
                return True
            buf = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(h, buf, n + 1)
            t = buf.value
            cn = cls.value
            # 原生窗口与其口令框优先；浏览器窗口只认本应用的独立应用窗口，
            # 避免把标题里同时含“手机”“电脑”的普通网页（例如 GitHub 仓库页）误判成应用窗口。
            is_native = (cn == 'PhoneShareNativeMain' or cn.startswith('PhoneShareInputDlg_'))
            is_app_browser = (cn == 'Chrome_WidgetWin_1' and
                              (t == '需要口令' or '手机 <-> 电脑' in t or t.startswith(APP)))
            if is_native or is_app_browser:
                try:
                    if u.IsHungAppWindow(h):
                        return True
                except Exception:
                    pass
                if is_native:
                    found.insert(0, h)
                else:
                    found.append(h)
            return True
        u.EnumWindows(EnumProc(cb), 0)
        if not found:
            return False
        h = found[0]
        u.ShowWindow(h, 9)          # SW_RESTORE：最小化时也还原
        u.SetForegroundWindow(h)
        return True
    except Exception:
        return False


_MUTEX = None
_BROWSER_LOCK = threading.Lock()
_LOCK_FILE = os.path.join(CFG_DIR, '.launcher.lock')


def process_image_path(pid):
    """读取 Windows 进程的可执行文件路径；读不到就返回空串。"""
    try:
        k32 = ctypes.WinDLL('kernel32', use_last_error=True)
        k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        k32.OpenProcess.restype = wintypes.HANDLE
        k32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD,
                                                   wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
        h = k32.OpenProcess(0x1000, False, int(pid))  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ''
        buf = ctypes.create_unicode_buffer(4096)
        size = wintypes.DWORD(4096)
        ok = k32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size))
        k32.CloseHandle(h)
        return buf.value if ok else ''
    except Exception:
        return ''


def launcher_owner_alive():
    """只要锁文件里的 PID 仍指向任意手机互传.exe，就认定已有实例。"""
    try:
        with open(_LOCK_FILE, encoding='utf-8') as f:
            pid = int(f.read().strip())
        if pid <= 0 or pid == os.getpid():
            return False
        path = process_image_path(pid)
        if not path:
            return False
        base = os.path.basename(path).lower()
        # PyInstaller 的路径格式差异较大；只认 basename，避免误判导致多开。
        return ('手机互传' in base) or (base == os.path.basename(sys.executable).lower())
    except Exception:
        return False


def release_launcher_lock():
    try:
        if os.path.isfile(_LOCK_FILE):
            os.remove(_LOCK_FILE)
    except Exception:
        pass


def acquire_single_instance():
    """只允许一个启动器常驻；第二个实例只请求已有实例显示窗口，然后退出。"""
    global _MUTEX
    # 互斥体在某些权限/会话组合下不可靠；锁文件负责兜底，避免重复启动器。
    try:
        if launcher_owner_alive():
            if not focus_existing_window():
                try:
                    os.makedirs(CFG_DIR, exist_ok=True)
                    with open(os.path.join(CFG_DIR, '.open_request'), 'w', encoding='utf-8') as f:
                        f.write(str(time.time()))
                except Exception:
                    pass
            return False
    except Exception:
        pass
    try:
        k32 = ctypes.WinDLL('kernel32', use_last_error=True)
        k32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
        k32.CreateMutexW.restype = wintypes.HANDLE
        k32.SetLastError.argtypes = [wintypes.DWORD]
        k32.SetLastError(0)
        _MUTEX = k32.CreateMutexW(None, True, 'Local\\PSTool_SingleInstance')
        if ctypes.get_last_error() == 183:      # ERROR_ALREADY_EXISTS
            if not focus_existing_window():
                try:
                    os.makedirs(CFG_DIR, exist_ok=True)
                    with open(os.path.join(CFG_DIR, '.open_request'), 'w', encoding='utf-8') as f:
                        f.write(str(time.time()))
                except Exception:
                    pass
            return False
        try:
            os.makedirs(CFG_DIR, exist_ok=True)
            with open(_LOCK_FILE, 'w', encoding='utf-8') as f:
                f.write(str(os.getpid()))
        except Exception:
            pass
    except Exception:
        pass
    return True


def local_service_healthy(port=8080):
    """判断本机端口上是否已有同源服务；用 HTTP 响应头识别，避免连到别的软件。"""
    import urllib.request
    try:
        r = urllib.request.urlopen('http://127.0.0.1:%d/' % port, timeout=1.0)
        server = r.headers.get('Server', '')
        r.read(512)
        r.close()
        return 'PhoneShare' in (server or '')
    except Exception:
        return False


def watch_open_request(url, on_quit=None):
    """托盘常驻时监听「再开一个窗口」的请求：只让已有窗口显示出来；
       同时监听主窗口的「退出整个程序」请求（.quit_request），收到后结束托盘。"""
    mark = os.path.join(CFG_DIR, '.open_request')
    quit_mark = os.path.join(CFG_DIR, '.quit_request')
    # 启动时把已存在的请求记为“已处理”，避免把上次残留的请求当成新请求。
    # 否则主流程刚开完窗口，这里又处理同一请求，会弹出第二个窗口。
    last = ''
    try:
        if os.path.isfile(mark):
            with open(mark, encoding='utf-8') as f:
                last = f.read().strip()
    except Exception:
        pass
    while True:
        time.sleep(0.7)
        try:
            if on_quit and os.path.isfile(quit_mark):
                try:
                    os.remove(quit_mark)
                except OSError:
                    pass
                on_quit()
                return
            if not os.path.isfile(mark):
                continue
            with open(mark, encoding='utf-8') as f:
                v = f.read().strip()
            if v and v != last:
                last = v
                # 已有窗口时只切到前面，不再新开窗口。
                if focus_existing_window():
                    continue
                open_native_app(url)
        except Exception:
            pass


def open_browser(url):
    """进程内串行化：主流程与 .open_request 监听线程可能同时请求开窗，
       必须加锁，否则窗口尚未建成时两处都检测不到，会各开一个窗口。"""
    with _BROWSER_LOCK:
        _open_browser_unlocked(url)


def _native_app_cmd(url):
    """定位原生窗口程序：优先同目录 exe，再取打包内嵌 exe，最后回退源码。"""
    base = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
    exe = os.path.join(base, DESKTOP_APP_EXE)
    if os.path.isfile(exe):
        return [exe, '--url=' + url]
    if os.path.isfile(DESKTOP_APP_SRC):
        return [DESKTOP_APP_SRC, '--url=' + url]
    py = os.path.join(base, 'desktop_app.py')
    if os.path.isfile(py):
        return [sys.executable, py, '--url=' + url]
    return None


def open_native_app(url):
    """优先打开纯 Win32 原生窗口；原生程序缺失时回退到浏览器独立窗口。"""
    with _BROWSER_LOCK:
        if focus_existing_window():
            return
        cmd = _native_app_cmd(url)
        if cmd:
            try:
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                for _ in range(30):
                    time.sleep(0.1)
                    if focus_existing_window():
                        return
            except OSError:
                pass
        _open_browser_unlocked(url)


def _open_browser_unlocked(url):
    """以独立应用窗口打开（无地址栏/标签栏，像独立软件），优先 Edge/Chrome 的 --app 模式。
       已经有窗口时只切到前面，不再重复开新窗口。
       关键：Edge --app 若因旧 profile 被占用而“静默失败”，这里会重试并兜底，
       保证窗口一定弹出来，不再出现“只在后台、打不开窗口”。"""
    if focus_existing_window():
        return
    prog = os.environ.get('ProgramFiles', r'C:\Program Files')
    prog86 = os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')
    local = os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Google')
    browsers = [
        os.path.join(prog86, 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
        os.path.join(prog, 'Microsoft', 'Edge', 'Application', 'msedge.exe'),
        os.path.join(prog, 'Google', 'Chrome', 'Application', 'chrome.exe'),
        os.path.join(prog86, 'Google', 'Chrome', 'Application', 'chrome.exe'),
        os.path.join(local, 'Chrome', 'Application', 'chrome.exe'),
    ]
    profile = os.path.join(CFG_DIR, 'winprofile')
    exe = next((b for b in browsers if os.path.isfile(b)), '')
    if exe:
        # 第一轮：用固定 profile；失败（没弹出）再换参数重试
        attempts = [
            ['--app=%s' % url, '--window-size=1200,840',
             '--user-data-dir=%s' % profile, '--no-first-run', '--no-default-browser-check'],
            # 第二轮：profile 可能被上次残留进程占用，换一个临时 profile
            ['--app=%s' % url, '--window-size=1200,840',
             '--user-data-dir=%s' % (profile + '2'), '--no-first-run',
             '--no-default-browser-check', '--disable-features=msEdgeSidebar'],
        ]
        for args in attempts:
            try:
                subprocess.Popen([exe] + args,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                continue
            # 给浏览器 2.5 秒把窗口建出来，出现即返回
            for _ in range(25):
                time.sleep(0.1)
                if focus_existing_window():
                    return
    # 仍没窗口：回退到系统默认浏览器直接打开页面（普通标签页，但至少能看能用）
    try:
        os.startfile(url)
    except Exception:
        try:
            subprocess.Popen(['cmd', '/c', 'start', '', url], shell=False)
        except Exception:
            pass


def main():
    if '--uninstall' in sys.argv:
        uninstall()
        return
    # 开机后台模式：只拉起服务与托盘、不自动弹窗口。
    # 用户仍可双击桌面图标或点托盘「打开窗口」正常打开界面。
    background = '--background' in sys.argv
    if not acquire_single_instance():
        # 已有实例在运行：必须先聚焦旧窗口并退出；不能继续往下走，
        # 否则第二个启动器会再起一份托盘和窗口，这就是用户看到的“多开了”。
        if focus_existing_window():
            return
        # 切不到窗口时，先确认已有实例的服务是否还在。只要服务可用，就写
        # .open_request 请已有托盘实例开窗，然后直接退出；绝不能自己再开一个
        # 窗口——这正是用户看到“打开一次弹出两个窗口”的原因。
        cfg2 = load_cfg()
        port2 = int(cfg2.get('port', 8080) or 8080)
        candidates = [port2] + [p for p in range(8080, 8090) if p != port2]
        url2 = None
        for cand_port in candidates:
            for _ in range(20):
                try:
                    s = socket.create_connection(('127.0.0.1', cand_port), timeout=0.3)
                    s.close()
                    url2 = 'http://127.0.0.1:%d' % cand_port
                    break
                except OSError:
                    time.sleep(0.1)
            if url2:
                break
        if url2:
            # 已有实例的服务在跑，请求它开窗口后退出，本进程不再开窗。
            try:
                os.makedirs(CFG_DIR, exist_ok=True)
                with open(os.path.join(CFG_DIR, '.open_request'), 'w', encoding='utf-8') as f:
                    f.write(str(time.time()))
            except Exception:
                pass
            return
        # 连已有实例的服务都找不到 —— 说明占着单实例锁的进程其实已经“空壳”
        # （没有窗口、没有可用服务）。这时才作为主实例继续往下走正常启动流程。
    cfg = load_cfg()
    if not cfg.get('done') or not cfg.get('share'):
        # 安装器已自动生成配置；这里只做兜底（例如手动拷贝 exe 使用时）
        share_fallback = os.path.join(os.path.expanduser('~'), APP + '共享')
        try:
            os.makedirs(share_fallback, exist_ok=True)
        except OSError:
            pass
        cfg = {'share': share_fallback, 'port': 8080, 'autostart': True, 'done': True}
        save_cfg(cfg)
        set_autostart(True)

    share = cfg['share']
    if not os.path.isdir(share):
        try:
            os.makedirs(share, exist_ok=True)
        except OSError:
            share = os.path.join(os.path.expanduser('~'), '手机互传共享')
            os.makedirs(share, exist_ok=True)
            cfg['share'] = share
            save_cfg(cfg)

    # 本机装了网页版时，共用它的口令、签名密钥和共享文件夹，两个窗口看到的内容完全一致
    shared = shared_settings_file()
    if shared:
        key = shared_session_key(shared)
        if key:
            env_session_key = key  # 稍后写进子进程 env
        else:
            env_session_key = ''
        web_share = shared_root(shared)
        if web_share and web_share != share:
            share = web_share
            cfg['share'] = share
            save_cfg(cfg)

    # 网页版服务已经在 8080 运行时，桌面版只复用它，不再另起 pstool-service。
    # 这样手机、网页版窗口、桌面版窗口共用 messages.json / groups.json / devices.json，
    # 群聊消息不会出现两份；也避免 8082/8083 多开。
    for p in (8080, 8081, 8082):
        if local_service_healthy(p):
            url = 'http://127.0.0.1:%d' % p
            if cfg.get('port') != p:
                cfg['port'] = p
                save_cfg(cfg)
            if not background:
                open_native_app(url)
            def open_shared_folder():
                try:
                    os.startfile(share)
                except Exception:
                    pass
            def quit_shared(icon=None, item=None):
                release_launcher_lock()
                try:
                    if icon:
                        icon.stop()
                except Exception:
                    pass
                os._exit(0)
            # 复用已有 8080 服务时同样必须监听 .open_request：
            # 否则托盘常驻期间双击桌面图标写入的开窗请求无人处理，界面不会弹出。
            threading.Thread(target=watch_open_request, args=(url,), daemon=True,
                             kwargs={'on_quit': lambda: quit_shared(None)}).start()
            icon = tray_icon(lambda: open_native_app(url), open_shared_folder, quit_shared)
            notify_stop = threading.Event()
            _notify_cfg = shared or os.path.join(CFG_DIR, '后台设置.txt')
            icon.run(setup=lambda _icon=None: start_notify_watcher(icon, url, _notify_cfg, notify_stop))
            return

    start_port = int(cfg.get('port', 8080) or 8080)
    service = ensure_service()
    env = os.environ.copy()
    env['PS_BASE_DIR'] = CFG_DIR
    if shared:
        env['PS_SHARED_SETTINGS'] = shared
        if env_session_key:
            env['PS_SESSION_KEY'] = env_session_key
    proc = None
    port = start_port
    # 端口探测通过后仍可能被别的进程抢先占用，启动后检测进程是否崩溃，
    # 崩溃就换下一个端口重试，避免弹「WinError 10048」错误框。
    for attempt in range(10):
        port = free_port(port if attempt == 0 else port)
        try:
            cand = spawn_service(service, port, share, env)
        except OSError:
            return
        time.sleep(0.5)
        if cand.poll() is None:
            proc = cand
            break
        port += 1
    if proc is None:
        return
    if cfg.get('port') != port:
        cfg['port'] = port
        save_cfg(cfg)

    url = 'http://127.0.0.1:%d' % port
    for _ in range(60):
        try:
            s = socket.create_connection(('127.0.0.1', port), timeout=0.3)
            s.close()
            break
        except OSError:
            if proc.poll() is not None:
                return
            time.sleep(0.15)

    def show():
        open_native_app(url)

    def open_folder():
        try:
            os.startfile(share)
        except Exception:
            pass

    # 守护线程：服务意外退出自动拉起（托盘退出时由 stopping 停止）
    stopping = threading.Event()
    holder = [proc, port]
    threading.Thread(target=guard_service, args=(holder, service, share, env, stopping),
                     daemon=True).start()
    threading.Thread(target=watch_open_request, args=(url,), daemon=True,
                     kwargs={'on_quit': lambda: quit_app(None)}).start()

    def quit_app(icon=None, item=None):
        release_launcher_lock()
        stopping.set()          # 先停守护，避免退出时又把服务拉起来
        try:
            holder[0].terminate()
        except Exception:
            pass
        try:
            if icon:
                icon.stop()
        except Exception:
            pass
        os._exit(0)

    if not background:
        open_native_app(url)
    icon = tray_icon(show, open_folder, quit_app)
    notify_stop = threading.Event()
    _notify_cfg = shared or os.path.join(CFG_DIR, '后台设置.txt')
    icon.run(setup=lambda _icon=None: start_notify_watcher(icon, url, _notify_cfg, notify_stop))  # 托盘常驻


if __name__ == '__main__':
    main()
