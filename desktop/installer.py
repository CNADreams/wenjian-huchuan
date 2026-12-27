#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
手机互传 桌面版 —— 安装器（原生对话框版，零 WebView2 依赖）
双击运行：可默认安装或自选目录，创建共享文件夹；首次打开时由用户设置管理员密码。
"""

import os
import sys
import json
import shutil
import subprocess
import secrets
import string

import native_ui

APP = '手机互传'
VER = '11.1.3'
LAUNCHER = APP + '.exe'
SERVICE = 'pstool-service.exe'


def res_dir():
    return getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))


def default_dir():
    """默认安装目录优先放在 D 盘，避免程序和数据分散到 C 盘。"""
    for root in ('D:\\', 'E:\\'):
        if os.path.isdir(root):
            return os.path.join(root, 'Program Files (x86)', APP)
    base = os.environ.get('LOCALAPPDATA') or os.path.expanduser('~')
    return os.path.join(base, APP)


def desktop_dir():
    p = os.path.join(os.path.expanduser('~'), 'Desktop')
    if os.path.isdir(p):
        return p
    try:
        import winreg
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders')
        v, _ = winreg.QueryValueEx(k, 'Desktop')
        return os.path.expandvars(v)
    except Exception:
        return os.path.join(os.path.expanduser('~'), 'Desktop')


def make_shortcut(path, target, workdir, icon=None):
    ps = (
        '$ws = New-Object -ComObject WScript.Shell; '
        '$sc = $ws.CreateShortcut("%s"); '
        '$sc.TargetPath = "%s"; '
        '$sc.WorkingDirectory = "%s"; '
        + ('$sc.IconLocation = "%s"; ' % (icon or target) if icon else '')
        + '$sc.Save()'
    ) % (path.replace('"', '\\"'), target.replace('"', '\\"'), workdir.replace('"', '\\"'))
    subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-Command', ps],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=20)


def write_uninstall(inst):
    try:
        import winreg
        k = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                             r'Software\Microsoft\Windows\CurrentVersion\Uninstall' + '\\' + APP)
        winreg.SetValueEx(k, 'DisplayName', 0, winreg.REG_SZ, APP + ' 桌面版')
        winreg.SetValueEx(k, 'DisplayVersion', 0, winreg.REG_SZ, VER)
        winreg.SetValueEx(k, 'Publisher', 0, winreg.REG_SZ, APP)
        winreg.SetValueEx(k, 'InstallLocation', 0, winreg.REG_SZ, inst)
        winreg.SetValueEx(k, 'UninstallString', 0, winreg.REG_SZ,
                          '"%s" --uninstall' % os.path.join(inst, LAUNCHER))
        winreg.CloseKey(k)
    except Exception:
        pass


def rand_pw(n=10):
    chars = string.ascii_letters + string.digits
    return ''.join(secrets.choice(chars) for _ in range(n))


def find_web_settings():
    """本机若同时装了网页版，返回它的 后台设置.txt，两边共用一个口令源。"""
    roots = []
    inst = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))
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


def read_pw_file(path):
    admin = guest = ''
    try:
        with open(path, encoding='utf-8-sig') as f:
            for line in f:
                label, sep, value = line.strip().partition('：')
                if not sep:
                    label, sep, value = line.strip().partition(':')
                if not sep:
                    continue
                label, value = label.strip(), value.strip()
                if label == '口令码':
                    admin = value
                elif label == '访客口令':
                    guest = value
    except OSError:
        pass
    return admin, guest


def setup_user_data():
    appdata = os.environ.get('APPDATA') or os.path.join(os.path.expanduser('~'), 'AppData', 'Roaming')
    cfg_dir = os.path.join(appdata, APP)
    os.makedirs(cfg_dir, exist_ok=True)

    share = os.path.join(os.path.expanduser('~'), APP + '共享')
    os.makedirs(share, exist_ok=True)

    admin_pw = ''
    guest_pw = ''
    settings = os.path.join(cfg_dir, '后台设置.txt')
    if not os.path.isfile(settings):
        with open(settings, 'w', encoding='utf-8') as f:
            f.write('# 手机互传 桌面版：首次打开时请自行设置管理员密码\n')
            f.write('口令码：\n')
            f.write('封禁：5 300\n')
    else:
        for line in open(settings, encoding='utf-8-sig'):
            line = line.strip()
            label, sep, value = line.partition('：')
            if not sep:
                label, sep, value = line.partition(':')
            if sep and '访客' in label:
                guest_pw = value
            elif sep and ('口令' in label or '密码' in label):
                admin_pw = value

    # 本机装了网页版时，桌面版共用它的口令/签名密钥/共享目录，桌面便签也写同一套
    web_cfg = find_web_settings()
    if web_cfg:
        wa, wg = read_pw_file(web_cfg)
        if wa:
            admin_pw = wa
        if wg:
            guest_pw = wg
        web_dir = os.path.dirname(web_cfg)
        key = os.path.join(web_dir, '.session_key')
        try:
            if not os.path.isfile(key) or os.path.getsize(key) != 32:
                with open(key, 'wb') as f:
                    f.write(os.urandom(32))
        except OSError:
            pass
        try:
            with open(os.path.join(web_dir, 'share_dir.txt'), encoding='utf-8-sig') as f:
                web_share = f.read().strip()
            if web_share and os.path.isdir(web_share):
                share = web_share
        except OSError:
            pass

    # 覆盖安装时保留用户此前自定义的共享文件夹，避免更新把它恢复为默认路径
    cfg = os.path.join(cfg_dir, 'desktop.json')
    if not web_cfg and os.path.isfile(cfg):
        try:
            with open(cfg, encoding='utf-8') as f:
                prev = json.load(f)
            prev_share = str((prev or {}).get('share') or '').strip()
            if prev_share and os.path.isdir(prev_share):
                share = prev_share
        except (OSError, ValueError):
            pass
    with open(cfg, 'w', encoding='utf-8') as f:
        json.dump({'share': share, 'port': 8080, 'autostart': True, 'done': True},
                  f, ensure_ascii=False, indent=2)

    note = ''
    try:
        note = os.path.join(desktop_dir(), '手机互传-登录口令.txt')
        with open(note, 'w', encoding='utf-8-sig') as f:
            f.write('手机互传 桌面版 使用说明\n')
            f.write('======================\n\n')
            f.write('首次打开：请自行设置管理员密码（至少 8 位）。\n')
            f.write('访问账号：管理员可在「账号」页为指定的人创建账号、密码、备注和权限。\n')
            f.write('访客口令：已取消，不再使用。\n\n')
            f.write('共享文件夹：%s\n\n' % share)
            f.write('手机连同一个 WiFi，浏览器打开软件窗口里显示的网址。\n')
            f.write('管理员密码可在软件里的「后台设置」修改。\n')
    except OSError:
        note = ''
    return share, admin_pw, guest_pw, note


def kill_running():
    """安装/覆盖前结束正在运行的旧实例，避免文件占用、端口和单实例锁残留。
       只结束本产品的进程，不影响其他程序。"""
    for name in (LAUNCHER, SERVICE, 'desktop_app.exe'):
        try:
            subprocess.run(['taskkill', '/F', '/IM', name],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
        except Exception:
            pass


def do_install(autostart=True, inst=None):
    inst = (inst or '').strip() or default_dir()
    os.makedirs(inst, exist_ok=True)
    # 关键：先把正在跑的旧版本停掉，否则 exe 被占用无法覆盖，
    # 旧进程还会占着单实例锁和端口，导致装完“只在后台打不开窗口”。
    kill_running()
    # 等旧进程真正退出（释放文件句柄、端口和单实例锁），避免覆盖失败或新实例抢不到锁
    import time as _t
    _t.sleep(1.2)
    for name in (LAUNCHER, SERVICE):
        src = os.path.join(res_dir(), name)
        if not os.path.isfile(src):
            raise IOError('安装包缺少文件：' + name)
        shutil.copy2(src, os.path.join(inst, name))
    exe = os.path.join(inst, LAUNCHER)
    make_shortcut(os.path.join(desktop_dir(), APP + '.lnk'), exe, inst, exe)
    sm = os.path.join(os.environ.get('APPDATA', ''), r'Microsoft\Windows\Start Menu\Programs')
    if os.path.isdir(sm):
        make_shortcut(os.path.join(sm, APP + '.lnk'), exe, inst, exe)
    write_uninstall(inst)
    if autostart:
        try:
            import winreg
            k = winreg.CreateKey(winreg.HKEY_CURRENT_USER,
                                 r'Software\Microsoft\Windows\CurrentVersion\Run')
            winreg.SetValueEx(k, APP, 0, winreg.REG_SZ, '"%s" --background' % exe)
            winreg.CloseKey(k)
        except Exception:
            pass
    share, admin_pw, guest_pw, note = setup_user_data()
    return exe, share, admin_pw, guest_pw, note


def main():
    picked = native_ui.install_dialog(default_dir(), VER)
    if not picked:
        native_ui.message('已取消安装。', '手机互传', 0x00000030)
        return
    inst, auto = picked

    try:
        exe, share, admin_pw, guest_pw, note = do_install(auto, inst)
    except Exception as e:
        native_ui.error('安装失败：\n%s' % e, '手机互传 桌面版')
        return

    msg = ('安装完成！\n\n'
           '安装位置：%s\n'
           '共享文件夹：%s\n\n'
           '首次打开时请自行设置管理员密码（至少 8 位）。\n'
           '之后可在「账号」页为指定的人创建账号、密码、备注和权限。\n'
           '访客口令已取消。\n\n'
           '点「确定」打开软件。' % (os.path.dirname(exe), share))
    native_ui.message(msg, '安装完成', 0x00000040)
    try:
        subprocess.Popen([exe], cwd=os.path.dirname(exe))
    except Exception:
        pass


if __name__ == '__main__':
    main()
