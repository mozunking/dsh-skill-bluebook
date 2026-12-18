#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第四道闸门：页卡／图卡检查（铁律「一页一页设计，一个图一个图画」的可查证据）。

用法：
    python3 scripts/pageplan_check.py pageplan.json --pdf 安韬蓝宝书-七上数学-知识册.pdf
    python3 scripts/pageplan_check.py pageplan.json --no-renders
    python3 scripts/pageplan_check.py --selftest     # 自检：正例必过、六个反例必红
    python3 scripts/pageplan_check.py --example      # 打印页卡骨架

查七样（全部可数）：
    1 页卡页数 = PDF 页数
    2 每页 why / blocks / layout / seen 齐全
    3 非固定页的 blocks 序列不得重复（重复＝套模板）
    4 图 id 唯一、SVG 指纹唯一（重复＝一图多用）
    5 每张图 <text> 中文标注 >= 3
    6 图下「怎么看」必须能在该页 PDF 文字里找到（防页卡写了、册子没印）
    7 每页 seen 有记录（禁「基本可以」这类空话）＋ renders/pNN.png 存在

输出一行：
    pageplan.json  pages=13 cards=13 dupblocks=0 figs=12 unique=12 seen=13/13 renders=13/13 OK

退出码：0 全过，1 有红项，2 用法错。
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdffallback as _pdf

MIN_WHY = 10
MIN_BLOCKS = 3
MIN_LABELS = 3
MIN_KAN = 8
MAX_FIGS_DEFAULT = 1
BANNED_SEEN = ('基本可以', '看着还行', '看着可以', 'ok', 'okay', '待看', '未完')
PUNCT = '，。：；、！？（）【】《》“”‘’·—…,.:;!?()[]{}<>"\'`|/\\-+ \t\r\n'


def norm_ws(s):
    return re.sub(r'\s+', '', s or '')


def norm_kan(s):
    """去掉标点与空白后比较，避免 pdftotext 断行/加空格造成假红。"""
    return ''.join(ch for ch in (s or '') if ch not in PUNCT)


def svg_sha(svg):
    return hashlib.sha1(norm_ws(svg).encode('utf-8')).hexdigest()[:12]


def load_plan(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def pdf_pages(pdf):
    return _pdf.page_count(pdf)


def pdf_page_text(pdf, n):
    return _pdf.text(pdf, page=n)


def check(plan, plan_path, pdf=None, check_renders=True, strict=False):
    errs, warns = [], []
    pages = plan.get('pages') or []
    max_figs = int(plan.get('max_figs_per_page') or MAX_FIGS_DEFAULT)
    base = os.path.dirname(os.path.abspath(plan_path))
    render_dir = os.path.join(base, 'renders')

    if not pages:
        errs.append('页卡为空：pages 必须是数组')

    seen_ok = 0
    seen_total = 0
    render_ok = 0
    render_total = 0
    seqs = {}
    fig_ids, fig_hash = {}, {}
    fig_total = 0

    for i, p in enumerate(pages, 1):
        pno = p.get('no', i)
        tag = 'p%d' % pno
        why = (p.get('why') or '').strip()
        blocks = [b.strip() for b in (p.get('blocks') or []) if str(b).strip()]
        layout = (p.get('layout') or '').strip()
        fixed = bool(p.get('fixed'))

        if len(norm_kan(why)) < MIN_WHY:
            errs.append('%s why 太短（< %d 字）：写“这页解决孩子哪一个问题”' % (tag, MIN_WHY))
        if len(blocks) < MIN_BLOCKS:
            errs.append('%s blocks 只有 %d 块（< %d）：按这页内容选块，不套四件套' % (tag, len(blocks), MIN_BLOCKS))
        if not layout:
            errs.append('%s layout 为空：写清分栏与顺序' % tag)
        if not (p.get('unit') or '').strip() or not (p.get('title') or '').strip():
            errs.append('%s unit/title 不能为空' % tag)

        if not fixed and blocks:
            key = tuple(blocks)
            if key in seqs:
                errs.append('%s 与 %s 的 blocks 序列完全相同（套模板）：换骨架或标 fixed' % (tag, seqs[key]))
            else:
                seqs[key] = tag

        # 每页 seen
        seen_total += 1
        seen = (p.get('seen') or '').strip()
        if not seen:
            errs.append('%s 缺 seen：渲出来亲眼看过后写“看到什么、改了什么”' % tag)
        elif any(b in seen.lower() or b in seen for b in BANNED_SEEN):
            errs.append('%s seen 是空话（%r）：写具体问题与改动' % (tag, seen))
        else:
            seen_ok += 1

        # 每页渲染图
        if check_renders:
            render_total += 1
            hits = []
            for pat in ('p%d.png', 'p%02d.png', 'p%d-*.png', 'p%d_*.png',
                        '%02d-*.png', '%02d_*.png'):
                hits += glob.glob(os.path.join(render_dir, pat % pno))
            if not hits:
                errs.append('%s 缺 renders/p%d.png：没渲这页等于没看' % (tag, pno))
            else:
                render_ok += 1

        # 图卡
        figs = p.get('figs')
        if figs is None and p.get('fig'):
            figs = [p['fig']]
        figs = figs or []
        if len(figs) > max_figs:
            errs.append('%s 图 %d 张（上限 %d）：放不下就扩页，不许挤' % (tag, len(figs), max_figs))
        page_txt = pdf_page_text(pdf, pno) if pdf else ''
        for j, f in enumerate(figs, 1):
            fig_total += 1
            fid = (f.get('id') or '').strip()
            if not fid:
                errs.append('%s 第 %d 张图缺 id（fig-<科目>-p<页>-<序号>）' % (tag, j))
            elif fid in fig_ids:
                errs.append('图 id 重复：%s 同时出现在 %s 和 %s' % (fid, fig_ids[fid], tag))
            else:
                fig_ids[fid] = tag
            svg = f.get('svg') or ''
            if not svg.strip():
                errs.append('%s 图 %s 没有内联 SVG' % (tag, fid or j))
            else:
                h = svg_sha(svg)
                if h in fig_hash:
                    errs.append('图指纹重复：%s 与 %s 共用同一张图（%s）——一图多用判红'
                                % (fid or tag, fig_hash[h], h))
                else:
                    fig_hash[h] = fid or tag
                labels = len(re.findall(r'<text\b', svg))
                if labels < MIN_LABELS:
                    errs.append('%s 图 %s 只有 %d 个中文标注（< %d）' % (tag, fid or j, labels, MIN_LABELS))
            kan = (f.get('kan') or '').strip()
            if len(norm_kan(kan)) < MIN_KAN:
                errs.append('%s 图 %s 缺「怎么看」（≥%d 字）' % (tag, fid or j, MIN_KAN))
            elif pdf and page_txt:
                if norm_kan(kan) not in norm_kan(page_txt):
                    errs.append('%s 图 %s 的「怎么看」在该页 PDF 里找不到——页卡与册子不一致' % (tag, fid or j))
            elif strict:
                warns.append('%s 图 %s 未做 PDF 交叉核对（无 --pdf）' % (tag, fid or j))

    n = len(pages)
    if pdf:
        pn = pdf_pages(pdf)
        if pn != n:
            errs.append('PDF 有 %d 页，页卡有 %d 页——页序没对齐' % (pn, n))
    if strict and not pdf:
        warns.append('未给 --pdf，页数/「怎么看」交叉核对未做')

    dupblocks = len([e for e in errs if 'blocks 序列' in e])
    stats = dict(pages=n, cards=n, dupblocks=dupblocks, figs=fig_total,
                 unique=len(fig_hash), seen='%d/%d' % (seen_ok, seen_total),
                 renders='%d/%d' % (render_ok, render_total) if check_renders else 'skip')
    return errs, warns, stats


def selftest():
    """正例必过、六个反例必红；自检不过说明闸门本身坏了。"""
    good_svg1 = '<svg viewBox="0 0 100 40"><text x="2" y="10">原点</text><text x="40" y="10">正方向</text><text x="70" y="10">3 格</text></svg>'
    good_svg2 = '<svg viewBox="0 0 100 40"><text x="2" y="10">第1步</text><text x="40" y="10">第2步</text><text x="70" y="10">所以</text></svg>'

    def page(no, blocks, fig=None, seen='20:10 看图：箭头压字，抬高 6px；下半页补一行易错。', fixed=False):
        p = {'no': no, 'unit': '第一单元 有理数', 'title': '数学 · 有理数 · 第 %d 页' % no,
             'why': '绝对值总错在符号上；这页让他看见绝对值是到原点的距离',
             'blocks': blocks, 'layout': '上 55% 考点表｜下 45% 图解＋自测', 'seen': seen}
        if fig:
            p['fig'] = fig
        if fixed:
            p['fixed'] = True
        return p

    fig1 = {'id': 'fig-math-p2-1', 'kan': '怎么看：先找数，再数到 0 有几格，与左右无关。', 'svg': good_svg1}
    fig2 = {'id': 'fig-math-p3-1', 'kan': '怎么看：先看条件，再看求什么，最后看第一步。', 'svg': good_svg2}

    cases = []
    good = {'kind': '知识册', 'book': '测试', 'max_figs_per_page': 1,
            'pages': [page(1, ['封面标题', '版本说明', '使用方法'], fixed=True),
                      page(2, ['考点速查表', '数轴图解＋怎么看', '合书自测'], fig1),
                      page(3, ['逐课速览', '✗错→✓对 对照', '填写栏'], fig2)]}
    cases.append(('正例', good, 0))

    dup = json.loads(json.dumps(good))
    dup['pages'][2]['blocks'] = list(dup['pages'][1]['blocks'])
    cases.append(('blocks 序列重复', dup, 1))

    samefig = json.loads(json.dumps(good))
    samefig['pages'][2]['fig']['svg'] = good_svg1
    cases.append(('图指纹重复', samefig, 1))

    shortwhy = json.loads(json.dumps(good))
    shortwhy['pages'][1]['why'] = '知识点'
    cases.append(('why 太短', shortwhy, 1))

    fewlabels = json.loads(json.dumps(good))
    fewlabels['pages'][1]['fig']['svg'] = '<svg><text>原点</text><text>正方向</text></svg>'
    cases.append(('标注不足', fewlabels, 1))

    badseen = json.loads(json.dumps(good))
    badseen['pages'][1]['seen'] = '基本可以'
    cases.append(('seen 空话', badseen, 1))

    tmp = tempfile.mkdtemp(prefix='pageplan_st_')
    os.makedirs(os.path.join(tmp, 'renders'), exist_ok=True)
    for n in (1, 2, 3):
        open(os.path.join(tmp, 'renders', 'p%d.png' % n), 'wb').write(b'\x89PNG\r\n\x1a\n')
    allok = True
    for name, plan, want in cases:
        path = os.path.join(tmp, 'pageplan.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(plan, f, ensure_ascii=False)
        errs, _warns, stats = check(plan, path, pdf=None, check_renders=True, strict=False)
        got = 0 if not errs else 1
        ok = got == want
        allok = allok and ok
        print('%-16s want=%d got=%d %s  %s' % (name, want, got, 'PASS' if ok else 'FAIL',
                                               '；'.join(errs)[:120]))

    # 缺渲染图：p2.png 删掉，必须红（且不能被 p10.png 之类误判为存在）
    p2 = os.path.join(tmp, 'renders', 'p2.png')
    os.remove(p2)
    open(os.path.join(tmp, 'renders', 'p10.png'), 'wb').write(b'\x89PNG\r\n\x1a\n')
    with open(os.path.join(tmp, 'pageplan.json'), 'w', encoding='utf-8') as f:
        json.dump(good, f, ensure_ascii=False)
    errs, _w, _s = check(good, os.path.join(tmp, 'pageplan.json'), check_renders=True)
    ok = any('缺 renders' in e for e in errs)
    allok = allok and ok
    print('%-16s want=1 got=%d %s  %s' % ('缺渲染图', 1 if errs else 0, 'PASS' if ok else 'FAIL',
                                          '；'.join(errs)[:120]))
    open(p2, 'wb').write(b'\x89PNG\r\n\x1a\n')
    print('SELFTEST', 'PASS' if allok else 'FAIL')
    return 0 if allok else 1


EXAMPLE = {
    'kind': '知识册', 'book': '七上数学·北京版', 'max_figs_per_page': 1,
    'pages': [{
        'no': 3, 'unit': '第一单元 有理数', 'title': '数学 · 有理数 · 数轴与绝对值',
        'why': '绝对值总错在符号上；这页让他看见“绝对值是到原点的距离”，先数格再脱符号',
        'blocks': ['考点速查表（3 行）', '数轴图解＋怎么看', '✗错→✓对 对照', '合书自测 2 题'],
        'layout': '上 55% 考点表｜下 45% 数轴图＋对照与自测',
        'fig': {'id': 'fig-math-p3-1',
                'kan': '怎么看：先在数轴上找到这个数，再数它到 0 有几格，格数就是绝对值。',
                'svg': '<svg viewBox="0 0 520 96"><text x="10" y="20">原点</text><text x="240" y="20">正方向</text><text x="420" y="20">到原点 3 格</text><line x1="20" y1="52" x2="500" y2="52" stroke="#16233a"/></svg>'},
        'seen': '20:14 看图：箭头压住 −3 标注，抬高 6px；下半页留白 21%，补一行“易错：|−3|≠−3”。'
    }]
}


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument('plan', nargs='?')
    ap.add_argument('--pdf')
    ap.add_argument('--no-renders', action='store_true')
    ap.add_argument('--strict', action='store_true')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--example', action='store_true')
    a = ap.parse_args()

    if a.selftest:
        return selftest()
    if a.example:
        print(json.dumps(EXAMPLE, ensure_ascii=False, indent=2))
        return 0
    if not a.plan:
        print(__doc__)
        return 2
    if not os.path.exists(a.plan):
        print('pageplan 不存在：%s' % a.plan)
        return 2
    if a.pdf and not os.path.exists(a.pdf):
        print('PDF 不存在：%s' % a.pdf)
        return 2

    plan = load_plan(a.plan)
    errs, warns, st = check(plan, a.plan, a.pdf, not a.no_renders, a.strict)
    print('%-30s pages=%-3d cards=%-3d dupblocks=%-2d figs=%-3d unique=%-3d seen=%s renders=%s %s'
          % (os.path.basename(a.plan), st['pages'], st['cards'], st['dupblocks'], st['figs'],
             st['unique'], st['seen'], st['renders'], 'OK' if not errs else 'FAIL'))
    for e in errs:
        print('  ✗', e)
    for w in warns:
        print('  ! ', w)
    return 0 if not errs else 1


if __name__ == '__main__':
    sys.exit(main())
