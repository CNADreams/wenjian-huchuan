# -*- coding: utf-8 -*-
"""为发布文件生成 SHA256SUMS，供下载者校验完整性。

用法：
    python tools/make_sha256sums.py dist/手机互传-安装包.exe dist/手机互传.zip
    python tools/make_sha256sums.py dist/*.exe --output dist/SHA256SUMS

输出格式与 sha256sum 兼容：<哈希>  <文件名>（仅文件名，不含目录）。
"""
import argparse
import hashlib
import os
import sys


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(description='生成 SHA256SUMS 校验文件')
    ap.add_argument('files', nargs='+', help='要校验的发布文件')
    ap.add_argument('--output', default='SHA256SUMS', help='输出文件（默认 ./SHA256SUMS）')
    args = ap.parse_args(argv)
    lines = []
    for path in args.files:
        if not os.path.isfile(path):
            print('跳过（不存在）：%s' % path, file=sys.stderr)
            continue
        lines.append('%s  %s' % (sha256_of(path), os.path.basename(path)))
    if not lines:
        print('没有可校验的文件', file=sys.stderr)
        return 1
    with open(args.output, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    print('已写入 %s（%d 个文件）' % (args.output, len(lines)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
