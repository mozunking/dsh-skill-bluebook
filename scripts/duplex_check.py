#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""检查蓝宝书 PDF 是否满足双面打印：每份页数为偶数。

用法：
    python3 duplex_check.py <目录或PDF> [<目录或PDF> ...]

退出码：0=全部偶数；1=有奇数页；2=未找到PDF。
"""
import glob
import os
import subprocess
import sys


def pdf_pages(path):
    out = subprocess.check_output(['pdfinfo', path], text=True)
    for line in out.splitlines():
        if line.startswith('Pages:'):
            return int(line.split()[1])
    raise RuntimeError('no Pages in pdfinfo: ' + path)


def collect(targets):
    files = []
    for t in targets:
        if os.path.isdir(t):
            files.extend(sorted(glob.glob(os.path.join(t, '*.pdf'))))
        elif t.lower().endswith('.pdf'):
            files.append(t)
    return files


def main():
    files = collect(sys.argv[1:] or ['.'])
    if not files:
        print('未找到 PDF')
        return 2
    bad = []
    for f in files:
        n = pdf_pages(f)
        ok = (n % 2 == 0)
        print('%s  %s  %d 页' % ('OK ' if ok else 'BAD', os.path.basename(f), n))
        if not ok:
            bad.append((f, n))
    print('\n合计 %d 本，奇数页 %d 本' % (len(files), len(bad)))
    if bad:
        for f, n in bad:
            print('  - %s：%d 页（需补 1 页有用途的末页）' % (f, n))
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
