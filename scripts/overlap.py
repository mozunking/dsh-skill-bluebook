#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""文字压字检测：用 pdftotext -bbox 找「词框互相重叠」的页，输出重叠面积比与词样。

用法: python3 overlap.py <目录> [文件...]
判据: 两个词的框交集面积 / 较小框面积 > 0.30 视为压字（0.30 以下多为字形边缘/下伸部分，忽略）
"""
import os
import re
import sys
import subprocess

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdffallback as pdf

TH = 0.30


def words_of(pdf_path):
    """返回按页分组的词框列表：[[(x0,y0,x1,y1,word), ...], ...]"""
    rows = pdf.words_bbox(pdf_path)
    pages = []
    cur = None
    for pno, x0, y0, x1, y1, w in rows:
        while len(pages) < pno:
            pages.append([])
        pages[pno - 1].append((x0, y0, x1, y1, w))
    return pages


def overlap_pairs(ws):
    hits = []
    n = len(ws)
    for i in range(n):
        x1, y1, x2, y2, t1 = ws[i]
        if not t1:
            continue
        for j in range(i + 1, n):
            a1, b1, a2, b2, t2 = ws[j]
            if not t2:
                continue
            ix = min(x2, a2) - max(x1, a1)
            iy = min(y2, b2) - max(y1, b1)
            if ix <= 0 or iy <= 0:
                continue
            inter = ix * iy
            s1 = max((x2 - x1) * (y2 - y1), 1e-6)
            s2 = max((a2 - a1) * (b2 - b1), 1e-6)
            ratio = inter / min(s1, s2)
            if ratio > TH:
                hits.append((round(ratio, 2), t1, t2))
    return hits


def main():
    d = sys.argv[1] if len(sys.argv) > 1 else '.'
    files = sys.argv[2:]
    if not files:
        files = sorted(f for f in os.listdir(d)
                       if f.endswith('.pdf') and '打印版' not in f
                       and not f.startswith(('备份', '_', 'test', '样张', '插页')))
    bad_total = 0
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(d, f)
        if not os.path.exists(p):
            print('!! 缺', p)
            continue
        pages = words_of(p)
        bad = [(i + 1, h) for i, ws in enumerate(pages) if (h := overlap_pairs(ws))]
        if bad:
            bad_total += 1
            print(f'NG {os.path.basename(p)}  页数={len(pages)}  压字页={[b[0] for b in bad]}')
            for no, hits in bad[:3]:
                for r, t1, t2 in hits[:3]:
                    print(f'   p{no} 重叠{r}  「{t1}」×「{t2}」')
        else:
            print(f'OK {os.path.basename(p)}  页数={len(pages)}  无压字')
    print(f'\n合计 {len(files)} 本，有压字 {bad_total} 本')
    return 0 if bad_total == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
