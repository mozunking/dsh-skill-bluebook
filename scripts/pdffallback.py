# -*- coding: utf-8 -*-
"""poppler 兼容层：环境里没有 pdftoppm/pdfinfo/pdftotext 时，用 PyMuPDF 顶上。

用法：脚本里 `import pdffallback as pdf`，然后
  pdf.page_count(pdf_path)            -> int
  pdf.render_pages(pdf_path, dpi, outdir, prefix='p')  -> [png 路径...]
  pdf.text(pdf_path, page=None)       -> str（page 为 1 起页码，None 为全文）
  pdf.words_bbox(pdf_path)            -> [(page, x0,y0,x1,y1, word), ...]

有 poppler 时会优先用它（结果与原技能包口径一致）；没有则静默退回 PyMuPDF。
"""
import os
import shutil
import subprocess


def _has(cmd):
    return shutil.which(cmd) is not None


HAS_POPPLER = all(_has(x) for x in ('pdftoppm', 'pdfinfo', 'pdftotext'))


def _need_fitz():
    try:
        import pymupdf  # 新版包名
        return pymupdf
    except ImportError:
        try:
            import fitz  # 旧版包名
            return fitz
        except ImportError:
            raise RuntimeError(
                '既没有 poppler，也没有 PyMuPDF。装一个：\n'
                '  pip install pymupdf\n'
                '或  brew install poppler'
            )


def page_count(pdf_path):
    if HAS_POPPLER:
        out = subprocess.run(['pdfinfo', pdf_path], capture_output=True, text=True).stdout
        for line in out.splitlines():
            if line.startswith('Pages:'):
                return int(line.split()[1])
        return 0
    doc = _need_fitz().open(pdf_path)
    n = doc.page_count
    doc.close()
    return n


def render_pages(pdf_path, dpi=100, outdir='.', prefix='p'):
    """把每页渲成 PNG，返回文件路径列表（按页码升序）。"""
    os.makedirs(outdir, exist_ok=True)
    if HAS_POPPLER:
        subprocess.run(['pdftoppm', '-r', str(dpi), '-png', pdf_path,
                        os.path.join(outdir, prefix)], check=True)
        files = [os.path.join(outdir, f) for f in os.listdir(outdir)
                 if f.startswith(prefix) and f.endswith('.png')]
        return sorted(files, key=lambda p: int(''.join(c for c in os.path.basename(p)[len(prefix):-4] if c.isdigit()) or 0))
    fitz = _need_fitz()
    doc = fitz.open(pdf_path)
    saved = []
    for i, page in enumerate(doc, 1):
        # 用 zoom 精确控制 DPI：72pt=1inch，zoom = dpi/72
        mat = fitz.Matrix(dpi / 72.0, dpi / 72.0)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        fp = os.path.join(outdir, '%s%02d.png' % (prefix, i))
        pix.save(fp)
        saved.append(fp)
    doc.close()
    return saved


def text(pdf_path, page=None):
    """page: 1 起页码；None 取全文。"""
    if HAS_POPPLER:
        cmd = ['pdftotext']
        if page is not None:
            cmd += ['-f', str(page), '-l', str(page)]
        cmd += ['-layout', pdf_path, '-']
        return subprocess.run(cmd, capture_output=True, text=True).stdout
    fitz = _need_fitz()
    doc = fitz.open(pdf_path)
    if page is None:
        s = '\n'.join(pg.get_text() for pg in doc)
    else:
        s = doc[page - 1].get_text()
    doc.close()
    return s


def words_bbox(pdf_path):
    """返回 [(page_no, x0, y0, x1, y1, word), ...]，坐标单位为 pt。"""
    if HAS_POPPLER:
        out = subprocess.run(['pdftotext', '-bbox', pdf_path, '-'],
                             capture_output=True, text=True).stdout
        import re
        rows = []
        cur = 0
        for line in out.splitlines():
            m = re.search(r'<page width="[^"]*" height="[^"]*">', line)
            if m:
                cur += 1
                continue
            m = re.match(r'\s*<word xMin="([\d.]+)" yMin="([\d.]+)" '
                         r'xMax="([\d.]+)" yMax="([\d.]+)">(.*)</word>', line)
            if m:
                rows.append((cur, float(m.group(1)), float(m.group(2)),
                             float(m.group(3)), float(m.group(4)), m.group(5)))
        return rows
    fitz = _need_fitz()
    doc = fitz.open(pdf_path)
    rows = []
    for i, pg in enumerate(doc, 1):
        for w in pg.get_text('words'):
            rows.append((i, w[0], w[1], w[2], w[3], w[4]))
    doc.close()
    return rows
