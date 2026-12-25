# -*- coding: utf-8 -*-
"""手机互传缓存清理脚本。

安全策略：
- 只处理白名单目录中的可再生缓存，不碰数据、配置、日志与程序主体。
- 只删除超过指定天数的缓存文件；__pycache__ 属于 Python 字节码缓存，可整体清理。
- build_* / dist_* 打包中间目录不在自动清理范围内。
- 每次运行把结果追加到 清理缓存.log。

用法：
  python 清理缓存.py            实际清理
  python 清理缓存.py --dry-run  只列出将清理的内容，不删除
"""

import os
import sys
import time
import datetime

BASE = r'D:\手机互传'
LOG = os.path.join(BASE, '程序', '清理缓存.log')
DRY = '--dry-run' in sys.argv
NOW = time.time()

# (目录, 天数阈值, 是否清理整个目录)
TARGETS = [
    (os.path.join(BASE, '程序', 'thumbcache'), 7, False),
    (os.path.join(BASE, '程序', '_uploadcache'), 7, False),
    (os.path.join(BASE, '程序', '_zipcache'), 7, False),
    (os.path.join(BASE, '程序', '__pycache__'), 0, True),
    (os.path.join(BASE, '桌面版', '__pycache__'), 0, True),
]

# 保护名单：这些文件绝不删除
PROTECT = {'messages.json', 'groups.json', 'devices.json', '后台设置.txt',
           'server.log', '清理缓存.log'}


def log(msg):
    line = '[%s] %s' % (datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), msg)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')
    print(line)


removed = 0
freed = 0

for folder, days, whole in TARGETS:
    if not os.path.isdir(folder):
        continue
    if whole:
        for root, dirs, files in os.walk(folder, topdown=False):
            for name in files:
                if name in PROTECT:
                    continue
                path = os.path.join(root, name)
                try:
                    size = os.path.getsize(path)
                    if not DRY:
                        os.remove(path)
                    removed += 1
                    freed += size
                except OSError:
                    pass
            for name in dirs:
                try:
                    if not DRY:
                        os.rmdir(os.path.join(root, name))
                except OSError:
                    pass
        try:
            if not DRY:
                os.rmdir(folder)
        except OSError:
            pass
    else:
        cutoff = NOW - days * 86400
        for root, _, files in os.walk(folder):
            for name in files:
                if name in PROTECT:
                    continue
                path = os.path.join(root, name)
                try:
                    if os.path.getmtime(path) >= cutoff:
                        continue
                    size = os.path.getsize(path)
                    if not DRY:
                        os.remove(path)
                    removed += 1
                    freed += size
                except OSError:
                    pass

tag = 'DRY-RUN' if DRY else 'CLEAN'
log('%s: removed=%d files, freed=%.2f MB' % (tag, removed, freed / 1024 / 1024))
