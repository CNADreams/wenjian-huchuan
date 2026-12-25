#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手机互传 · 一键启动辅助脚本（由根目录 启动服务.bat 调用）。

它只使用标准库，负责四件事：
1. 首次运行时在 server\\后台设置.txt 生成随机管理员口令并打印；
2. 找到可用端口（默认 8080，被占用时自动顺延）；
3. 启动 server\\serve.py，并把共享目录固定为仓库下的 共享文件 文件夹；
4. 等待服务就绪后用默认浏览器打开页面。
"""

import os
import secrets
import socket
import string
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SERVER = os.path.join(ROOT, 'server')
CONFIG = os.path.join(SERVER, '后台设置.txt')
SHARED = os.path.join(ROOT, '共享文件')


def ensure_config():
    """首次运行生成本地口令配置；已有配置则不动。返回新生成的口令或 None。"""
    if os.path.isfile(CONFIG):
        return None
    pw = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(16))
    text = (
        '# 手机互传 · 后台设置（首次启动自动生成）\n'
        '# 把「口令码」改成你自己的强口令，保存即生效；请不要把本文件上传到公开仓库。\n'
        '口令码：%s\n'
        '封禁：5 1000\n'
        '访客口令：\n' % pw
    )
    os.makedirs(SERVER, exist_ok=True)
    with open(CONFIG, 'w', encoding='utf-8', newline='') as f:
        f.write(text)
    return pw


def is_phoneshare(port):
    """检查端口上的服务是不是 PhoneShare。"""
    try:
        req = urllib.request.Request('http://127.0.0.1:%d/' % port, method='GET')
        with urllib.request.urlopen(req, timeout=1.5) as resp:
            return 'PhoneShare' in (resp.headers.get('Server') or '')
    except urllib.error.HTTPError as e:
        return 'PhoneShare' in (e.headers.get('Server') or '')
    except Exception:
        return False


def port_free(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        s.bind(('127.0.0.1', port))
        return True
    except OSError:
        return False
    finally:
        s.close()


def pick_port(start):
    for port in range(start, start + 30):
        if is_phoneshare(port):
            return port, True
        if port_free(port):
            return port, False
    return None, False


def main():
    start = 8080
    if len(sys.argv) > 1:
        try:
            start = int(sys.argv[1])
        except ValueError:
            pass

    port, already = pick_port(start)
    if port is None:
        print('找不到可用端口（%d 到 %d 都被占用）。' % (start, start + 29))
        return 1

    url = 'http://127.0.0.1:%d/' % port
    if already:
        print('手机互传服务已经在运行：%s' % url)
        webbrowser.open(url)
        return 0

    pw = ensure_config()
    if pw:
        print('=' * 58)
        print('首次运行已生成管理员口令码：%s' % pw)
        print('请记下它；登录和后台设置都要用，文件在：server\\后台设置.txt')
        print('=' * 58)
    else:
        print('使用已有配置文件：server\\后台设置.txt')

    os.makedirs(SHARED, exist_ok=True)
    print('正在启动服务，端口 %d ...' % port)
    proc = subprocess.Popen(
        [sys.executable, os.path.join(SERVER, 'serve.py'), str(port), SHARED],
        cwd=SERVER,
    )

    ready = False
    for _ in range(75):
        if proc.poll() is not None:
            break
        if is_phoneshare(port):
            ready = True
            break
        time.sleep(0.2)

    if not ready:
        if proc.poll() is None:
            print('等待服务启动超时，请查看 server\\server.log。')
        else:
            print('服务启动失败（退出码 %s），请查看 server\\server.log。' % proc.returncode)
        return 1

    print('服务已启动：%s' % url)
    print('共享文件夹：%s' % SHARED)
    print('按 Ctrl+C 或关闭此窗口可停止服务。')
    try:
        webbrowser.open(url)
    except Exception:
        pass
    try:
        return proc.wait()
    except KeyboardInterrupt:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        return 0


if __name__ == '__main__':
    sys.exit(main())
