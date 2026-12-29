# -*- coding: utf-8 -*-
"""手机互传单 exe 入口：一个文件同时承担启动器 / 桌面窗口 / 本地服务。

模式（命令行参数区分）：
  （无参数）/ --background / --uninstall  启动器：托盘常驻，拉起服务子进程
  --desktop --url=http://127.0.0.1:端口    原生桌面窗口
  --service 端口 共享目录                  本地 HTTP 服务

启动器拉起子进程时指向自身（sys.executable）并带模式参数，
因此发布包只需要一个「手机互传.exe」。
"""
import os
import sys


def parse_mode(argv):
    """从 argv 解析运行模式，返回 (mode, rest)。纯函数，便于测试。"""
    args = list(argv[1:])
    if args and args[0] == '--service':
        return 'service', args[1:]
    if args and args[0] == '--desktop':
        return 'desktop', args[1:]
    return 'launcher', args


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    mode, rest = parse_mode(argv)
    if mode == 'service':
        # serve.py 在 import 时按 sys.argv[1]=端口、sys.argv[2]=共享目录解析，
        # 必须先改写 argv 再 import。
        sys.argv = [argv[0]] + rest
        # 源码运行时 serve.py 在 ../server；打包后作为顶层模块内嵌。
        here = os.path.dirname(os.path.abspath(__file__))
        for cand in (here, os.path.join(here, '..', 'server')):
            cand = os.path.normpath(cand)
            if os.path.isfile(os.path.join(cand, 'serve.py')) and cand not in sys.path:
                sys.path.insert(0, cand)
        import serve
        serve.main()
        return 0
    if mode == 'desktop':
        sys.argv = [argv[0]] + rest
        import desktop_app
        return desktop_app.main()
    sys.argv = [argv[0]] + rest
    import launcher
    launcher.main()
    return 0


if __name__ == '__main__':
    sys.exit(main())
