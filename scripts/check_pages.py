#!/usr/bin/env python3
"""安韬蓝宝书闸门：页数 / 页码 / 填充率 / 页脚压线。

用法：
    python3 scripts/check_pages.py 安韬蓝宝书-七上数学.pdf [更多.pdf ...]
    python3 scripts/check_pages.py --plan pageplan.json <pdf>

    --plan 可选：读取 pageplan.json 中 `"fill_exempt": true` + `"fill_reason": "…"`
    的页面，把这些页从低填充 FAIL 中单列为 exempt（仅限结构性留白；交付说明须写明理由）。

输出一行：
    xxx.pdf   pages=13 pgnum=13 minfill=84.2 maxband=9 low=[]
    （有 fill_exempt 时末尾追加 exempt=[(页码, 填充率), …]）

合格线：minfill >= 80、maxband <= 12、low 为空（exempt 单列，不算低填充）。
指标算法见 scripts/measure_fill.py 顶部注释。
退出码：0 全合格，1 有不合格项（方便脚本串起来用）。
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdffallback as pdf

MIN_FILL = 80.0   # 最低填充率（%）
MAX_BAND = 12     # 页脚区最多墨迹行数


def measure(pdf_path, dpi=80):
    """返回 (页数, 每页fill, 每页band)。"""
    n = pdf.page_count(pdf_path)
    d = tempfile.mkdtemp(prefix='lbk_')
    try:
        files = pdf.render_pages(pdf_path, dpi=dpi, outdir=d, prefix='p')
        fills, bands = [], []
        for p in files:
            im = Image.open(p).convert('L')
            w, h = im.size
            px = im.load()
            last = 0
            for y in range(int(h * 0.88)):          # 只扫页面上 88%
                if any(px[x, y] < 200 for x in range(0, w, 3)):
                    last = y
            band = [y for y in range(int(h * 0.895), int(h * 0.95))
                    if any(px[x, y] < 200 for x in range(0, w, 2))]
            fills.append(round(last / h * 100, 1))
            bands.append(len(band))
        return n, fills, bands
    finally:
        shutil.rmtree(d, True)


def main():
    args = sys.argv[1:]
    plan = None
    if '--plan' in args:
        k = args.index('--plan')
        if k + 1 >= len(args):
            print('用法错误：--plan 需要 pageplan.json')
            return 2
        plan_path = args[k + 1]
        del args[k:k + 2]
        try:
            with open(plan_path, encoding='utf-8') as fh:
                plan = json.load(fh)
        except Exception as e:
            print('pageplan 读取失败：%s' % e)
            return 2
    files = args
    if not files:
        print(__doc__)
        return 2
    exempt_nos = set()
    if plan:
        for pg in (plan.get('pages') or []):
            if pg.get('fill_exempt') is True and str(pg.get('fill_reason') or '').strip():
                exempt_nos.add(pg.get('no'))
    bad = 0
    for f in files:
        if not os.path.exists(f):
            print('%-34s MISSING' % f)
            bad += 1
            continue
        n, fills, bands = measure(f)
        txt = pdf.text(f)
        hits = len(re.findall(r'第\s*\d+\s*页\s*/\s*共\s*\d+\s*页', txt))
        low_all = [(i + 1, v) for i, v in enumerate(fills) if v < MIN_FILL - 1]
        exempt = [(no, v) for no, v in low_all if no in exempt_nos]
        low = [(no, v) for no, v in low_all if no not in exempt_nos]
        # 封面不印页码，允许少 1 个页码。
        cover = ('2026 年' in txt and ('系统知识册' in txt or '题型方法册' in txt))
        pg_ok = (hits >= n) or (cover and hits >= n - 1)
        ok = pg_ok and n > 0 and not low and max(bands or [0]) <= MAX_BAND
        extra = (' exempt=%s' % (exempt[:6],)) if exempt else ''
        print('%-34s pages=%-3d pgnum=%-3d minfill=%.1f maxband=%d low=%s%s %s' % (
            os.path.basename(f), n, hits,
            min(fills) if fills else 0, max(bands) if bands else 0,
            low[:6], extra, 'OK' if ok else 'FAIL'))
        if not ok:
            bad += 1
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
