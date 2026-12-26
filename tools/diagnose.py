#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手机互传 · 一键检测修复（由根目录 检测修复.bat 调用）。

检查项目：Python 版本、源码完整性、运行依赖、口令配置、共享目录、端口与服务响应。
发现可修复问题时自动生成配置/目录、切换端口或启动服务；最后打印检测结果。
"""

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_server as rs

OK = '[通过]'
FIX = '[已修复]'
FAIL = '[异常]'


def http_get(port):
    try:
        with urllib.request.urlopen('http://127.0.0.1:%d/' % port, timeout=2.5) as r:
            return r.status, r.headers.get('Server', ''), r.read(4096).decode('utf-8', 'ignore')
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get('Server', ''), ''
    except Exception:
        return None, '', ''


def main():
    start = 8080
    no_browser = False
    for arg in sys.argv[1:]:
        if arg == '--no-browser':
            no_browser = True
        else:
            try:
                start = int(arg)
            except ValueError:
                pass

    print('=' * 60)
    print('手机互传 · 一键检测修复')
    print('=' * 60)

    v = sys.version_info
    if v >= (3, 9):
        print('%s Python 版本：%d.%d.%d' % (OK, v[0], v[1], v[2]))
    else:
        print('%s Python 版本过低：%d.%d.%d，请安装 Python 3.12 或 3.13' % (FAIL, v[0], v[1], v[2]))
        return 1

    required = ('server/serve.py', 'requirements.txt', 'tools/run_server.py')
    missing = [rel for rel in required if not os.path.isfile(os.path.join(rs.ROOT, *rel.split('/')))]
    if missing:
        print('%s 源码完整性：缺少 %s' % (FAIL, ', '.join(missing)))
        return 1
    print('%s 源码完整性：关键文件齐全' % OK)

    missing_mods = []
    for mod in ('segno', 'pystray', 'PIL'):
        try:
            __import__(mod)
        except Exception:
            missing_mods.append(mod)
    if missing_mods:
        print('%s 运行依赖：缺少模块 %s，请重新运行 检测修复.bat 自动重装依赖' % (FAIL, ', '.join(missing_mods)))
        return 1
    print('%s 运行依赖：segno / pystray / Pillow 已就绪' % OK)

    pw = rs.ensure_config()
    if pw:
        print('%s 口令配置：已生成 server\\后台设置.txt' % FIX)
        print('    随机管理员口令：%s' % pw)
        print('    请记下它；之后可在 server\\后台设置.txt 修改。')
    else:
        print('%s 口令配置：server\\后台设置.txt 已存在' % OK)

    if not os.path.isdir(rs.SHARED):
        os.makedirs(rs.SHARED, exist_ok=True)
        print('%s 共享目录：已创建 %s' % (FIX, rs.SHARED))
    else:
        print('%s 共享目录：%s' % (OK, rs.SHARED))

    port, already = rs.pick_port(start)
    if port is None:
        print('%s 端口检查：%d 到 %d 都被占用，请关闭占用端口的程序后重试' % (FAIL, start, start + 29))
        return 1

    if already:
        code, srv, _body = http_get(port)
        if 'PhoneShare' in srv:
            print('%s 本地服务：已在运行，端口 %d，HTTP %s，%s' % (OK, port, code, srv))
            print('-' * 60)
            print('检测完成：服务运行正常。')
            print('访问地址：http://127.0.0.1:%d/' % port)
            return 0
        print('%s 服务校验：端口 %d 有响应但不是 PhoneShare 服务' % (FAIL, port))
        return 1

    print('%s 本地服务：尚未运行，正在启动（端口 %d）...' % (FIX, port))
    os.makedirs(rs.SHARED, exist_ok=True)
    proc = subprocess.Popen(
        [sys.executable, os.path.join(rs.SERVER, 'serve.py'), str(port), rs.SHARED],
        cwd=rs.SERVER,
    )
    ready = False
    for _ in range(75):
        if proc.poll() is not None:
            break
        if rs.is_phoneshare(port):
            ready = True
            break
        time.sleep(0.2)
    if not ready:
        print('%s 本地服务：启动失败，请查看 server\\server.log' % FAIL)
        return 1

    code, srv, _body = http_get(port)
    print('%s 本地服务：启动成功，端口 %d，HTTP %s，%s' % (OK, port, code, srv))
    print('-' * 60)
    print('检测完成：服务运行正常；按 Ctrl+C 或关闭本窗口可停止服务。')
    print('访问地址：http://127.0.0.1:%d/' % port)
    try:
        if not no_browser:
            webbrowser.open('http://127.0.0.1:%d/' % port)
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
