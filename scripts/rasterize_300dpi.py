#!/usr/bin/env python3
"""打印前栅格化：把矢量 PDF 逐页渲成 300dpi 位图再重新拼成 PDF。

为什么必须做
------------
WeasyPrint 内嵌的 Noto CJK `.otf`（CFF）字体嵌入信息非法。屏幕上字对的，但
**Epson L4260 会把英文和数字整片丢掉**。栅格化后每页是位图，不依赖字体嵌入。

实现（2026-12-13 修）
--------------------
**必须用 poppler（pdftoppm）渲染**：它能把这种"非法 CFF"正确渲出字形。
**Ghostscript `pdfimage24` 不能用**——实测它会把 CFF 渲成乱码（数字/字母/中文全糊），
虽然元数据"0 字体、页数对"看起来正常，但内容是错的（血泪教训：只核元数据不核字形＝没检查）。

拼接优先用 **img2pdf**（无损快，14 页约 1 秒）；没装则回落 PIL。
一条 14 页 A4@300dpi 实测约 13 秒。

用法：
    python3 scripts/rasterize_300dpi.py 安韬蓝宝书-七上数学.pdf
    # → 生成 安韬蓝宝书-七上数学-打印版.pdf
"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

DPI = 300


def _combine(imgs, dst):
    try:
        import img2pdf
        with open(dst, 'wb') as f:
            f.write(img2pdf.convert(imgs))
        return
    except Exception:
        pass
    from PIL import Image
    pages = [Image.open(p).convert('RGB') for p in imgs]
    pages[0].save(dst, 'PDF', resolution=DPI, save_all=True, append_images=pages[1:])


def rasterize(src, dst):
    d = tempfile.mkdtemp(prefix='lbk_r_')
    try:
        subprocess.run(['pdftoppm', '-r', str(DPI), '-png', src, d + '/p'], check=True)
        imgs = sorted(glob.glob(d + '/p-*.png'))
        if not imgs:
            raise SystemExit('没有渲出任何页，检查 pdftoppm 是否可用')
        _combine(imgs, dst)
        print('OK %s  页数=%d  体积=%.1f MB' % (
            dst, _pagecount(dst), os.path.getsize(dst) / 1024 / 1024))
    finally:
        shutil.rmtree(d, True)


def _pagecount(pdf):
    try:
        out = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
        for line in out.splitlines():
            if line.startswith('Pages:'):
                return int(line.split(':')[1].strip())
    except Exception:
        pass
    return 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + '-打印版.pdf'
    rasterize(src, dst)
