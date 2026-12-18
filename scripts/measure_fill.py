#!/usr/bin/env python3
"""逐页填充率明细。

用法：
    python3 scripts/measure_fill.py 安韬蓝宝书-七上数学.pdf

指标说明
--------
fill（填充率）：把页面渲成灰度图，从顶部往下扫到 88% 高度，找**最后一行有墨**的位置 y，
               fill = y / 页高 * 100。
               含义＝"页面上墨一直铺到哪儿"。fill 80 表示正文占满上面 80%，下面空了 20%。

band（页脚压线）：统计 y 在 [89.5%, 95%] 区间内的"有墨行数"。
               只有页脚文字时约 8–12 行；≥16 多半是正文压进了页脚区（会盖字／被裁）。

为什么只用像素、不用 pdftotext：
   pdftotext 的 bbox 对绝对定位元素会给出恒定值，测不出留白。像素法才准。
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdffallback as _pdf


def measure(pdf, dpi=80):
    d = tempfile.mkdtemp(prefix='lbk_')
    try:
        files = _pdf.render_pages(pdf, dpi=dpi, outdir=d, prefix='p')
        out = []
        for p in files:
            im = Image.open(p).convert('L')
            w, h = im.size
            px = im.load()
            last = 0
            for y in range(int(h * 0.88)):
                if any(px[x, y] < 200 for x in range(0, w, 3)):
                    last = y
            band = [y for y in range(int(h * 0.895), int(h * 0.95))
                    if any(px[x, y] < 200 for x in range(0, w, 2))]
            out.append((round(last / h * 100, 1), len(band)))
        return out
    finally:
        shutil.rmtree(d, True)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    for i, (fill, band) in enumerate(measure(sys.argv[1]), 1):
        flag = '' if fill >= 80 and band <= 12 else '   <== 不合格'
        print('%02d fill=%.1f band=%d%s' % (i, fill, band, flag))
