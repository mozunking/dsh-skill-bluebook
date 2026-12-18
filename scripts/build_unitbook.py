# -*- coding: utf-8 -*-
"""通用按单元知识册生成器：概述 + 每单元2页（地图页＋卡片页）+ 年表/模板 + 自测
用法：python3 build_unitbook.py <data模块名> <输出文件名>
"""
import sys, importlib, importlib.util, os, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate_tables import validate_tables

# 渲染后端：weasyprint 优先；导入失败（缺 pango/cairo 等系统库）自动退到 Chromium
_RENDERER = None
try:
    from weasyprint import HTML
    _RENDERER = 'weasyprint'
except Exception:  # noqa: BLE001
    _RENDERER = 'chromium'


def _find_chromium():
    """按优先级找可用的 Chromium/Chrome 可执行文件。"""
    cands = [
        os.path.expanduser('~/Library/Caches/ms-playwright/chromium-*/chrome-mac-arm64/'
                           'Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing'),
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        '/Applications/Chromium.app/Contents/MacOS/Chromium',
        '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
        '/usr/bin/chromium',
        '/usr/bin/google-chrome',
    ]
    import glob
    for c in cands:
        hits = sorted(glob.glob(c))
        for h in hits:
            if os.path.isfile(h) and os.access(h, os.X_OK):
                return h
    return None


def _render_chromium(html, out):
    """用 Chromium headless 把 HTML 打成 A4 PDF。"""
    exe = _find_chromium()
    if not exe:
        raise RuntimeError(
            'weasyprint 不可用，且找不到 Chromium/Chrome。\n'
            '任选其一：(1) 装系统库让 weasyprint 可用；(2) 装 Chrome/Chromium；'
            '(3) 跑 bash install.sh 看提示。'
        )
    with tempfile.TemporaryDirectory() as td:
        src = os.path.join(td, 'book.html')
        with open(src, 'w', encoding='utf-8') as f:
            f.write(html)
        cmd = [exe, '--headless', '--disable-gpu', '--no-sandbox',
               '--no-pdf-header-footer',
               '--print-to-pdf=' + os.path.abspath(out),
               'file://' + src]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if not os.path.exists(out) or os.path.getsize(out) == 0:
            raise RuntimeError('Chromium 出 PDF 失败：' + (r.stderr or r.stdout)[-800:])
    print('  [renderer=chromium]', os.path.basename(exe))


def _load(mod_name):
    """数据模块：既接受模块名（data.xxx），也接受文件路径（data/xxx.py）。"""
    p = mod_name if mod_name.endswith('.py') else mod_name + '.py'
    if os.path.exists(p):
        spec = importlib.util.spec_from_file_location('lbk_data', os.path.abspath(p))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    return importlib.import_module(mod_name)

CSS = (
 '@page{size:A4;margin:0}'
 '*{box-sizing:border-box}'
 'body{margin:0;font-family:"Noto Sans CJK SC","Source Han Sans SC","WenQuanYi Zen Hei","Microsoft YaHei","PingFang SC",sans-serif;color:#0f172a}'
 '.page{width:210mm;height:279mm;page-break-after:always;overflow:hidden;position:relative}'
 '.inner{padding:10mm 10mm 8mm 10mm;height:279mm;overflow:hidden}'
 '.uh{display:inline-block;font-size:8pt;color:#0284c7;border:0.6pt solid #7dd3fc;border-radius:2px;padding:0.3mm 1.8mm;background:#f0f9ff;margin-bottom:1.6mm}'
 'h1{font-size:15pt;margin:0 0 1.2mm;color:#0284c7}'
 '.sub{font-size:8.6pt;color:#475569;margin:0 0 2.2mm}'
 '.card{border:0.7pt solid #cbd5e1;border-radius:2.6mm;padding:2mm 2.6mm 2.2mm;margin:0 0 2.4mm;background:#fff}'
 '.card h3{font-size:9.6pt;margin:0 0 1.3mm;color:#0284c7}'
 '.blue{border-color:#7dd3fc;background:#f0f9ff}'
 '.green{border-color:#86efac;background:#f6fef9}'
 '.amber{border-color:#fcd34d;background:#fffbeb}'
 '.row{display:flex;gap:2.6mm}.w50{width:50%}.w63{width:63%}.w37{width:37%}'
 '.li{font-size:10pt;line-height:1.66;margin:0 0 1mm}'
 '.q{font-size:9.5pt;line-height:1.6;margin:0 0 1mm}'
 '.en{font-size:9.2pt;color:#334155;margin:0;line-height:1.6}'
 '.why{color:#475569;font-size:8.2pt}'
 '.ck{display:inline-block;width:3mm;height:3mm;border:1px solid #64748b;margin-right:1.1mm;vertical-align:-0.4mm}'
 'table.g{width:100%;border-collapse:collapse;font-size:9.6pt;table-layout:auto}'
 'table.g th,table.g td{border:0.5pt solid #94a3b8;padding:0.7mm 1.1mm;vertical-align:top;line-height:1.38;word-break:normal;overflow-wrap:break-word}'
 # 兜底：即使某表没给宽度，首列也不许被压成一字一行
 'table.g th:first-child{min-width:16mm}'
 'table.g th{background:#f0f9ff;color:#0284c7}'
 '.tight th,.tight td{padding:0.6mm 1.15mm;font-size:9.1pt}'
 '.ln{border-bottom:0.5pt solid #94a3b8;height:6.6mm;margin-top:0.4mm}'
 '.foot{position:absolute;left:10mm;right:10mm;bottom:5mm;font-size:7.1pt;line-height:1.25;color:#64748b;border-top:0.5px solid #cbd5e1;padding-top:0.5mm}'
 '.ver{position:absolute;right:10mm;bottom:8.6mm;font-size:7.4pt;color:#92400e;border:0.5pt dashed #f59e0b;border-radius:2px;padding:0.2mm 1.6mm;background:#fffbeb}'
 '.pgno{position:absolute;right:10mm;top:6mm;font-size:8.2pt;color:#0284c7;border:0.5pt solid #7dd3fc;border-radius:2px;padding:0.2mm 1.6mm;background:#f0f9ff}'
 '.draw{border:0.6pt dashed #64748b;border-radius:2mm;background:#fbfdff}'
 '.draw .tip{font-size:8.2pt;color:#64748b;padding:1mm 1.4mm 0}'
 '.lg{display:flex;flex-wrap:wrap;gap:1.2mm 2mm}'
 '.lg .it{width:47%;font-size:8.4pt;line-height:1.45;display:flex;align-items:center;gap:1.2mm}'
 '.lg .sw{display:inline-block;width:4.2mm;height:4.2mm;border:0.6pt solid #475569;flex:none}'
 '.blank{display:inline-block;min-width:14mm;border-bottom:0.5pt solid #64748b}'
 '.mini{font-size:8pt;color:#475569;line-height:1.45}'
)

def tbl(rows, widths=None, cls='g', total=None):
    """total: 表格可用宽度(mm)。半宽卡片里必须传，否则按 184mm 算会压出卡框。"""
    """widths 给了就用 colgroup 显式定列宽。

    为什么必须用 colgroup：Chromium 的自动列宽比 WeasyPrint 激进得多，
    首列遇到长中文会被压到 1 个字宽，整体竖排并撑破表格下限、压进页脚。
    colgroup 是 Chromium 下唯一稳定的定宽方式（th/td 上的 min-width 会被
    table-layout:fixed 忽略）。
    """
    ncol = len(rows[0])
    if not (widths and len(widths) >= ncol):
        first = '18%'
        rest = ('%.4f' % ((100 - 18) / (ncol - 1))) + '%' if ncol > 1 else '82%'
        widths = [first] + [rest] * (ncol - 1)
    # Chromium 对百分比列宽解析不稳（遇长中文仍会把列压窄）。
    # 改成绝对 mm：正文宽度约 186mm（A4 210 - 两边各 12mm 内边距）
    TOTAL_MM = float(total) if total else 184.0  # 190mm 正文 − 卡片左右内边距
    mm = []
    for w in widths:
        try:
            mm.append(TOTAL_MM * float(str(w).rstrip('%')) / 100.0)
        except (TypeError, ValueError):
            mm.append(TOTAL_MM / ncol)
    h = '<table class="%s"><colgroup>' % cls
    h += ''.join('<col style="width:%.1fmm">' % v for v in mm)
    h += '</colgroup><tr>'
    for i, c in enumerate(rows[0]):
        h += '<th style="width:%.1fmm;min-width:%.1fmm;max-width:%.1fmm">%s</th>' % (
            mm[i], mm[i], mm[i], c)
    h += '</tr>'
    for r in rows[1:]:
        h += '<tr>' + ''.join('<td>%s</td>' % c for c in r) + '</tr>'
    return h + '</table>'

def render_block(bl):
    """逐页自定义区块（数据模块按需给，缺省不出）：
    ('tbl',cls,title,rows,widths) ('list',cls,title,items) ('lines',cls,title,n)
    ('split',(cls,title,items),w,(cls,title,items)) ('note',cls,text)"""
    k = bl[0]
    if k == 'tbl':
        _, cls, title, rows, widths = bl[:5]
        return '<div class="card %s"><h3>%s</h3>%s</div>' % (cls, title, tbl(rows, widths, 'tight g'))
    if k == 'list':
        _, cls, title, items = bl
        return '<div class="card %s"><h3>%s</h3>' % (cls, title) + ''.join('<div class="li">%s</div>' % x for x in items) + '</div>'
    if k == 'lines':
        _, cls, title, n = bl
        return '<div class="card %s"><h3>%s</h3>' % (cls, title) + '<div class="ln"></div>' * n + '</div>'
    if k == 'split':
        _, (c1, t1, i1), w, (c2, t2, i2) = bl
        return ('<div class="row"><div class="card %s" style="width:%s"><h3>%s</h3>' % (c1, w, t1)
                + ''.join('<div class="en">%s</div>' % x for x in i1) + '</div>'
                + '<div class="card %s"><h3>%s</h3>' % (c2, t2)
                + ''.join('<div class="en">%s</div>' % x for x in i2) + '</div></div>')
    if k == 'note':
        _, cls, text = bl
        return '<div class="card %s"><div class="li">%s</div></div>' % (cls, text)
    if k == 'draw':
        _, cls, title, tip, hmm = bl
        return ('<div class="card %s"><h3>%s</h3><div class="draw" style="height:%smm">'
                '<div class="tip">%s</div></div></div>' % (cls, title, hmm, tip))
    if k == 'code':
        _, title, lines = bl[:3]
        body = ''.join('<div class="cl">%s</div>' % x for x in lines)
        return '<div class="card blue"><h3>%s</h3><div class="code">%s</div></div>' % (title, body)
    if k == 'fig':
        _, svg, note = bl[:3]
        return ('<div class="figbox">' + svg +
                ('<div class="fignote">' + note + '</div>' if note else '') + '</div>')
    if k == 'legend':
        _, cls, title, items = bl
        h = '<div class="card %s"><h3>%s</h3><div class="lg">' % (cls, title)
        for color, label in items:
            h += '<div class="it"><span class="sw" style="background:%s"></span>%s</div>' % (color, label)
        return h + '</div></div>'
    return ''

def page0(B):
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s</div>' % B['label']
    b += '<h1>%s</h1><div class="sub">%s</div>' % (B['title'], B['sub'])
    if B.get('vernote'):
        b += '<div class="ver">版本：%s</div>' % B['vernote']
    b += '<div class="card blue"><h3>%s</h3>' % B['tablename'] + tbl(B['table'], B['tablew']) + '</div>'
    b += '<div class="row"><div class="card w63"><h3>这本怎么用（三步，别贪多）</h3>'
    b += ''.join('<div class="li">%s</div>' % x for x in B['how']) + '</div>'
    b += '<div class="card w37 amber"><h3>一句话记住</h3>'
    b += ''.join('<div class="li">%s</div>' % x for x in B['memo']) + '</div></div>'
    if B.get('tocplan'):
        b += ('<div class="row"><div class="card" style="width:50%"><h3>目录（本册页码）</h3>'
              + tbl(B['toc'], ['16%', '54%', '30%'], 'tight', total=88) + '</div>'
              + '<div class="card" style="width:48%%"><h3>%s</h3>' % B['planname']
              + tbl(B['plan'], ['16%', '52%', '32%'], 'tight', total=85) + '</div></div>')
    else:
        b += '<div class="card"><h3>目录（本册页码）</h3>' + tbl(B['toc'], ['14%', '52%', '34%'], 'tight') + '</div>'
        b += '<div class="card"><h3>%s</h3>' % B['planname'] + tbl(B['plan'], ['14%', '56%', '30%'], 'tight') + '</div>'
    b += '<div class="card amber"><h3>%s</h3>' % B.get('pchecktitle', '抽查法')
    for x in B.get('pcheck', ['① 你念年代，他说事件；你念事件，他说“为什么”和“有什么影响”。',
                              '② 你挑一条卡片遮住右侧，让他说内容；说不出的翻回上一页。',
                              '③ 每周一次：让他用 2 分钟把四单元串成一段话讲给你听。']):
        b += '<div class="li">%s</div>' % x
    b += '</div>'
    b += '<div class="foot">%s ｜ 第 1 页 ｜ 全册概述</div></div>' % B['foot']
    return b

def figbox(u):
    """复杂概念图解：u['fig'] 为内联 SVG，u['fignote'] 为「怎么看」一句话。"""
    f = u.get('fig')
    if not f:
        return ''
    note = u.get('fignote', '')
    return ('<div class="figbox">' + f +
            ('<div class="fignote">' + note + '</div>' if note else '') + '</div>')



def pageCover(B):
    """结构化封面：品牌行／书名／篇名／信息卡／四篇卡／页数条／页脚。"""
    b = '<div class="page"><div class="cover">'
    b += '<div class="cv-top">%s<span class="r">%s</span></div>' % (B.get('coverbrand', ''), B.get('coverstd', ''))
    b += '<div class="cv-ttl">%s</div>' % B['title']
    b += '<div class="cv-sub">%s</div>' % B.get('coversub', '')
    rows = ''.join('<div>%s</div>' % r for r in B.get('coverinfo', []))
    b += '<div class="cv-info">%s</div>' % rows
    b += '<div class="cv-grid">' + ''.join(
        '<div class="cv-card"><b>%s</b><span>%s</span></div>' % (n, p) for n, p in B.get('coverchips', [])) + '</div>'
    segs = ''.join('<i style="width:%.2f%%;background:%s"></i>' % (100.0 * n / max(1, sum(x[0] for x in B.get('coverbar', []))), c)
                   for n, c in B.get('coverbar', []))
    b += '<div class="cv-bar">%s</div>' % segs
    b += '<div class="cv-note">%s</div>' % B.get('covernote', '')
    _cf = B.get('coverfoot', '')
    for _pfx in ('安韬蓝宝书 ｜ ', '安韬蓝宝书　｜　', '安韬蓝宝书 ｜', '安韬蓝宝书　｜'):
        _cf = _cf.replace(_pfx, '')
    b += '<div class="cv-foot">%s</div>' % _cf
    b += '</div></div>'
    return b


def pagePreface(B, no):
    """前言页：本册怎么用、结构、计划、抽查法（原封面上的概述内容搬到这里）。"""
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s · 前言</div>' % B['short']
    b += '<h1>前言：这本怎么用</h1>'

    b += '<div class="card blue"><h3>%s</h3>' % B['tablename'] + tbl(B['table'], B['tablew']) + '</div>'
    b += '<div class="row"><div class="card w63"><h3>用法三步</h3>'
    b += ''.join('<div class="li">%s</div>' % x for x in B['how']) + '</div>'
    b += '<div class="card w37 amber"><h3>一句话记住</h3>'
    b += ''.join('<div class="li">%s</div>' % x for x in B['memo']) + '</div></div>'
    if B.get('plan'):
        b += '<div class="card"><h3>%s</h3>' % B['planname'] + tbl(B['plan'], ['12%', '48%', '40%'], 'tight') + '</div>'
    b += '<div class="card amber"><h3>%s</h3>' % B.get('pchecktitle', '抽查法')
    for x in B.get('pcheck', []):
        b += '<div class="li">%s</div>' % x
    b += '</div>'
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ 前言</div></div>' % (B['foot'], no)
    return b


def pageTOC2(B, no, rows=None, mark=''):
    """规范目录：章节号＋点线＋页码右对齐，支持分组标题行（首列为 '#'）。"""
    b = '<div class="page"><div class="inner"><div class="toc%s">' % (' loose' if len(rows if rows is not None else B['tocpage']) <= 36 else '')
    b += '<div class="uh">%s · 目录</div>' % B['short']
    b += '<h1>目　录%s</h1>' % mark

    for r in (rows if rows is not None else B['tocpage']):
        if r[0] == '#':
            b += '<div class="grp">%s</div>' % r[1]
        else:
            b += ('<div class="row"><div class="c1">%s</div><div class="c2">%s</div>'
                  '<div class="c3">%s</div></div>') % (r[0], r[1], r[2])
    b += '</div>'
    if B.get('tocfoot'):
        b += '<div class="card" style="margin-top:3mm"><div class="li">%s</div></div>' % B['tocfoot']
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ 目录</div></div>' % (B['foot'], no)
    return b


def pageTOC(B, no):
    """第 2 页：完整目录（篇/单元/页码）。"""
    rows = [('篇／单元', '内容', '页码')] + [tuple(r) for r in B['tocpage']]
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s · 目录</div>' % B['short']
    b += '<h1>目录</h1>'
    b += '<div class="sub">按篇查：每个单元两页——第 1 页速查与拆解，第 2 页卡片与代码/模板。页码为实际页序。</div>'
    b += '<div class="card">' + tbl(rows, B.get('tocpagew', ['26%', '56%', '18%']), 'tight g') + '</div>'
    if B.get('tocnote'):
        b += '<div class="card amber"><h3>怎么用这本目录</h3>'
        b += ''.join('<div class="li">%s</div>' % x for x in B['tocnote'])
        b += '</div>'
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ 目录</div></div>' % (B['foot'], no)
    return b


def pageA(B, u, no):
    ul = u.get('ul', '第%s单元' % u['no'])
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s · %s · 知识地图</div>' % (B['short'], ul)
    b += '<h1>%s %s</h1>' % (ul, u['name'])
    b += '<div class="sub">%s</div>' % u['sub']
    b += '<div class="card blue"><h3>考点速查</h3>'
    _ph = u.get('pointhead') or ('考点', '要点', '怎么考／例子')
    if isinstance(_ph, str):
        _ph = (_ph, '要点', '怎么考／例子')
    b += tbl([_ph] + u['points'], u.get('pointw', ['16%', '30%', '54%'])) + '</div>'
    b += '<div class="card"><h3>逐节速览</h3>'
    b += tbl(u['sight'], u['sightw'], 'tight g') + '</div>'
    b += '<div class="row"><div class="card w63 amber"><h3>易错陷阱（丢分都在这）</h3>'
    b += ''.join('<div class="en">%d. %s</div>' % (i + 1, e) for i, e in enumerate(u['errors'])) + '</div>'
    b += '<div class="card w37 green"><h3>合书自测</h3>'
    b += ''.join('<div class="li"><span class="ck"></span>%s</div>' % s for s in u['selftest']) + '</div></div>'
    for bl in u.get('blocksA', []):
        b += render_block(bl)
    if u.get('mats'):
        b += '<div class="card blue"><h3>%s</h3>' % B.get('matsname', '材料题')
        for i, (q, a) in enumerate(u['mats']):
            b += '<div class="q"><b>%d．</b>%s</div>' % (i + 1, q)
            b += '<div class="li why">参考：%s</div>' % a
        b += '</div>'
    if u.get('draft'):
        b += '<div class="card"><h3>%s</h3>' % u.get('draftname', '草稿区（竖式、画图、列式都写这里）')
        b += '<div class="ln"></div>' * u['draft'] + '</div>'
    b += figbox(u)
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ %s %s</div></div>' % (B['foot'], no, ul, u['name'])
    return b

def pageB(B, u, no):
    ul = u.get('ul', '第%s单元' % u['no'])
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s · %s · 必背卡片</div>' % (B['short'], ul)
    b += '<h1>%s %s · 必背与模板</h1>' % (ul, u['name'])

    b += '<div class="card blue"><h3>核心卡片</h3>'
    b += tbl(u['cards'], u['cardsw'], 'tight g' if B.get('tightcards') else 'g')
    b += '</div>'
    b += '<div class="card green"><h3>默写填空</h3>'
    b += ''.join('<div class="q">%s</div>' % f for f in u['fills']) + '</div>'
    b += '<div class="card amber"><h3>答题模板</h3>'
    b += ''.join('<div class="li">%s</div>' % t for t in u['templates']) + '</div>'
    for bl in u.get('blocksB', []):
        b += render_block(bl)
    if not (B.get('nocheck') or u.get('nopcheck')):
      b += '<div class="card blue"><h3>%s</h3>' % B.get('pchecktitle', '抽查法')
      for x in (u.get('pcheck2') or B.get('pcheck2') or B.get('pcheck') or ['① 你念年代，他说事件；念事件，他说影响。',
                                               '② 你挑一条卡片遮住右边，让他说内容。',
                                               '③ 你只问一句：“这件事对后来有什么影响？”']):
        b += '<div class="li">%s</div>' % x
      b += '</div>'
    b += '<div class="card"><h3>我的错题与疑问</h3>'
    b += '<div class="ln"></div>' * u.get('nlines', 2) + '</div>'
    if not (u.get('noquiz2') or B.get('noquiz2')):
        b += '<div class="card green"><h3>本页自测</h3>'
        b += '<div class="li">① 说出本单元 3 个必背项的名称；② 任选 1 项说出具体内容；③ 说出 1 个易错点。</div>'
        b += '<div class="ln"></div><div class="ln"></div></div>'
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ %s 必背卡片</div></div>' % (B['foot'], no, ul)
    return b

def pageExtra(B, ex, no):
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s</div>' % ex['uh']
    b += '<h1>%s</h1>' % ex['title']
    b += '<div class="sub">%s</div>' % ex['note']
    b += '<div class="card">' + tbl(ex['rows'], ex['widths'], 'g') + '</div>'
    for bl in ex.get('blocks', []):
        b += render_block(bl)
    if ex.get('bullets'):
        b += '<div class="card amber"><h3>%s</h3>' % ex.get('bname', '怎么用这张表')
        b += ''.join('<div class="li">%s</div>' % x for x in ex['bullets'])
        b += '</div>'
    if ex.get('lines'):
        b += '<div class="card green"><h3>%s</h3>' % ex.get('lname', '自测（遮住右列，逐行说全）')
        b += '<div class="ln"></div>' * ex['lines'] + '</div>'
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ %s</div></div>' % (B['foot'], no, ex['foot'])
    return b


def pageMap(B, ex, no):
    """填图动手页（三段式）：填图任务＋图例＋要点"""
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s</div>' % ex['uh']
    b += '<h1>%s</h1>' % ex['title']
    b += '<div class="sub">%s</div>' % ex['note']
    b += '<div class="row"><div class="card blue" style="width:%s">' % ex.get('taskw', '62%')
    b += '<h3>%s</h3>' % ex['taskname']
    b += ''.join('<div class="en">%s</div>' % x for x in ex['task'])
    b += '<div class="draw" style="height:%smm"><div class="tip">%s</div></div></div>' % (
        ex.get('drawh', 74), ex.get('drawtip', ''))
    b += '<div class="card green" style="width:36%%"><h3>%s</h3><div class="lg">' % ex['lgname']
    for color, label in ex['legend']:
        b += '<div class="it"><span class="sw" style="background:%s"></span>%s</div>' % (color, label)
    b += '</div>'
    if ex.get('lgnote'):
        b += '<div class="mini" style="margin-top:1.2mm">%s</div>' % ex['lgnote']
    b += '</div></div>'
    if ex.get('rows2'):
        b += '<div class="card"><h3>%s</h3>' % ex.get('name2', '任务 B')
        b += tbl(ex['rows2'], ex.get('widths2'), 'tight g') + '</div>'
    if ex.get('rows3'):
        b += '<div class="card"><h3>%s</h3>' % ex.get('name3', '任务 C')
        b += tbl(ex['rows3'], ex.get('widths3'), 'tight g') + '</div>'
    if ex.get('bullets'):
        b += '<div class="card amber"><h3>%s</h3>' % ex.get('bname', '要点：画完自查')
        b += ''.join('<div class="li">%s</div>' % x for x in ex['bullets'])
        b += '</div>'
    if ex.get('lines'):
        b += '<div class="card green"><h3>%s</h3>' % ex.get('lname', '我的地图问题（写下来问老师）')
        b += '<div class="ln"></div>' * ex['lines'] + '</div>'
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ %s</div></div>' % (B['foot'], no, ex['foot'])
    return b


def pageFinal(B, no):
    b = '<div class="page"><div class="inner">'
    b += '<div class="uh">%s · 期末自测</div>' % B['short']
    b += '<h1>%s</h1>' % B.get('finaltitle', '期末判断与材料题（先做，再对答案）')
    b += '<div class="sub">%s</div>' % B.get('finalsub', '判断题改一个关键词就错；材料题按“看时间—找关键词—对课本—写结论”四步')
    b += '<div class="card"><h3>判断 15 题（对/错，错在哪）</h3>'
    b += tbl([('说法', '对/错', '错在哪')] + [(j[0], '', '') for j in B['judge']], ['56%', '12%', '32%'], 'tight g') + '</div>'
    b += '<div class="card amber"><h3>参考答案（左右对半，按学号查）</h3>'
    js = B['judge']; half = (len(js) + 1) // 2
    rows = [('题', '答案', '题', '答案')]
    for i in range(half):
        def _a(j):
            return (j[1] + ' ' + ((j[2] if len(j) > 2 else '') or '')).strip()
        rows.append(('%d' % (i + 1), _a(js[i]),
                     ('%d' % (i + 1 + half)) if i + half < len(js) else '',
                     _a(js[i + half]) if i + half < len(js) else ''))
    b += tbl(rows, ['6%', '44%', '6%', '44%'], 'tight g') + '</div>'
    b += '<div class="card green"><h3>%s</h3>' % B.get('last3name', '最后 3 天')
    b += ''.join('<div class="li">%s</div>' % x for x in B['last3']) + '</div>'
    b += '<div class="foot">%s ｜ 第 %d 页 ｜ 期末自测</div></div>' % (B['foot'], no)
    return b

CHKCSS = """
.cover{position:relative;height:279mm;background:#fff;overflow:hidden}.cv-top{position:absolute;top:14mm;left:18mm;right:18mm;font-size:9pt;color:#0369a1;letter-spacing:1px}.cv-top .r{float:right;color:#64748b;letter-spacing:0}.cv-ttl{position:absolute;top:38mm;left:18mm;right:18mm;font-size:34pt;font-weight:700;color:#0f172a;line-height:1.2}.cv-sub{position:absolute;top:66mm;left:18mm;right:18mm;font-size:15pt;color:#0284c7}.cv-info{position:absolute;top:88mm;left:18mm;right:18mm;border:0.7pt solid #7dd3fc;border-radius:2.6mm;background:#f0f9ff;padding:3mm 4mm;font-size:9.4pt;line-height:1.85;color:#1f2937}.cv-grid{position:absolute;top:140mm;left:18mm;right:18mm}.cv-card{display:inline-block;width:40mm;margin-right:3mm;border:0.7pt solid #cbd5e1;border-radius:2.6mm;padding:5mm 3mm;text-align:center;vertical-align:top}.cv-card b{display:block;font-size:11pt;color:#0284c7;margin-bottom:1.4mm}.cv-card span{font-size:9.6pt;color:#475569}.cv-bar{position:absolute;top:212mm;left:18mm;right:18mm;height:7mm;border-radius:1mm;overflow:hidden;border:0.5pt solid #cbd5e1}.cv-bar i{display:inline-block;height:7mm;float:left}.cv-note{position:absolute;top:220mm;left:18mm;right:18mm;font-size:8.6pt;color:#64748b}.cv-foot{position:absolute;top:246mm;left:18mm;right:18mm;border-top:0.6pt solid #94a3b8;padding-top:2.6mm;font-size:8.4pt;color:#475569}.toc .row{display:flex;font-size:8.7pt;line-height:1.43;border-bottom:0.5pt dotted #cbd5e1}.toc .grp{font-size:10.2pt;color:#0369a1;background:#f0f9ff;padding:1mm 2mm;margin:2.6mm 0 1mm;border-left:3px solid #0284c7}.toc .c1{width:22mm;color:#0284c7}.toc .c2{flex:1}.toc .c3{width:18mm;text-align:right;color:#334155}.lead{font-size:9.8pt;line-height:1.9;color:#1f2937}.toc .grp{font-size:9.8pt;color:#0369a1;background:#f0f9ff;padding:0.7mm 2mm;margin:1.2mm 0 0.4mm;border-left:3px solid #0284c7}.toc .row{display:flex;font-size:8.7pt;line-height:1.5;border-bottom:0.5pt dotted #cbd5e1}.toc.loose .row{line-height:1.9;font-size:9.2pt}.toc.loose .grp{margin:4mm 0 1.6mm}.toc .c1{width:24mm;color:#0284c7}.toc .c2{flex:1}.toc .c3{width:18mm;text-align:right;color:#334155}.lead{font-size:9.8pt;line-height:1.9;color:#1f2937}
.code .cl{font-family:"DejaVu Sans Mono",monospace;font-size:8.3pt;line-height:1.42;white-space:pre-wrap}
.card{position:relative}
.chk{position:absolute;right:6px;top:5px;font-weight:400;font-size:6.9pt;color:#8595ab;
     letter-spacing:.2px;white-space:nowrap;border:1px solid #c9d6e6;border-radius:3px;
     padding:0 3px;line-height:1.5;background:#fff}
.figbox{margin-top:4px;border:1px solid #dbe5f2;border-radius:6px;padding:4px 6px;background:#fbfdff}
.figbox svg{width:100%;height:auto;display:block}
.fignote{font-size:6.9pt;color:#5a6d88;margin-top:2px;line-height:1.45}
"""

CHK = '<span class="chk">\u25a1\u4f1a \u25a1\u6a21\u7cca \u25a1\u4e0d\u4f1a</span>'

DEFAULTS = {'label': '', 'short': '', 'title': '', 'sub': '', 'foot': '',
            'tablename': '本册结构', 'table': [], 'tablew': ['20%', '50%', '30%'],
            'how': [], 'memo': [], 'toc': [], 'planname': '使用计划', 'plan': [],
            'judge': [], 'last3': []}


def build(mod_name, out):
    D = _load(mod_name)
    B = D.BOOK
    for _k, _v in DEFAULTS.items():
        B.setdefault(_k, _v)
    # 旧样例数据只有 toc（含表头行）；无 tocpage 时回退到 toc，避免 KeyError。
    if 'tocpage' not in B:
        rows = list(B.get('toc', []))
        if rows and str(rows[0][0]).strip() in ('单元', '篇／单元', '章', '课', '模块', '专题'):
            rows = rows[1:]
        B['tocpage'] = rows
    _t = B['tocpage']
    import math as _m
    _npages = max(1, int(_m.ceil(len(_t) / 60.0)))
    _chunks, _start = [], 0
    for _k in range(_npages):
        _left_pages = _npages - _k
        _target = _start + int(round((len(_t) - _start) / float(_left_pages)))
        _cut = min(len(_t), _target)
        if _k < _npages - 1:
            for _p in range(_cut, _start, -1):
                if _p < len(_t) and _t[_p][0] == '#':
                    _cut = _p
                    break
        _chunks.append(_t[_start:_cut])
        _start = _cut
    PAGES = [pageCover(B)]
    _n = 2
    for _k, _c in enumerate(_chunks):
        PAGES.append(pageTOC2(B, _n, _c, '' if _k == 0 else '（续）')); _n += 1
    PAGES.append(pagePreface(B, _n)); no = _n + 1
    UDEF = {'no': '', 'name': '', 'sub': '', 'points': [], 'pointw': '52%',
            'pointhead': ('考点', '要点', '怎么考／例子'), 'sight': [], 'sightw': '46%', 'errors': [],
            'selftest': [], 'cards': [], 'cardsw': '42%', 'fills': [],
            'templates': [], 'mats': [], 'matsname': '例题与材料',
            'draft': [], 'draftname': '演算区'}
    for u in D.UNITS:
        for _k, _v in UDEF.items():
            u.setdefault(_k, _v)
    for u in D.UNITS:
        PAGES.append(pageA(B, u, no)); no += 1
        PAGES.append(pageB(B, u, no)); no += 1
    for ex in D.EXTRAS:
        for _k, _v in {'title': '附录', 'uh': '附录', 'note': '', 'rows': [],
                       'widths': ['30%', '70%'], 'rows2': [], 'widths2': ['30%', '70%'],
                       'rows3': [], 'widths3': ['30%', '70%'], 'task': [],
                       'taskname': '任务', 'bullets': [], 'lines': 0, 'lname': '',
                       'legend': [], 'lgname': '图例', 'lgnote': ''}.items():
            ex.setdefault(_k, _v)
        ex.setdefault('foot', B['foot'])
        PAGES.append(pageMap(B, ex, no) if ex.get('layout') == 'map' else pageExtra(B, ex, no)); no += 1
    PAGES.append(pageFinal(B, no))
    # 三态勾选格：只在单元页（第1页之后、末页之前）注入
    for _i in range(1, len(PAGES) - 1):
        if 'class="toc"' in PAGES[_i] or '前言' in PAGES[_i]:
            continue
        if 'class="page"' in PAGES[_i]:
            PAGES[_i] = PAGES[_i].replace('<h3>', '<h3>' + CHK)
    PAGES = [x + '</div>' for x in PAGES]
    BODY = ''
    for i, p in enumerate(PAGES, 1):
        if '<div class="cover">' in p:
            p = p.replace('<div class="cover">',
                          '<div class="cover"><div class="pgno" style="background:transparent;border:0;color:#94a3b8">第 %d 页 / 共 %d 页</div>' % (i, len(PAGES)), 1)
        BODY += p.replace('<div class="inner">',
                          '<div class="inner"><div class="pgno">第 %d 页 / 共 %d 页</div>' % (i, len(PAGES)), 1)
    extra = B.get('le', '') + CHKCSS
    full_html = ('<html><head><meta charset="utf-8"><style>' + CSS + extra
                 + '</style></head><body>' + BODY + '</body></html>')
    validate_tables(full_html)
    if _RENDERER == 'weasyprint':
        opts = {'full_fonts': True} if os.environ.get('FASTFONT') else {}
        HTML(string=full_html).write_pdf(out, **opts)
    else:
        _render_chromium(full_html, out)
    print('written', out, len(PAGES), 'pages')

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
