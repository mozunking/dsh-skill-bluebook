#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""蓝宝书第五道闸门（v4.0）：图解/表格/封面/定位表/去重检查。

用法：
    python3 scripts/visual_audit.py book.pdf [更多pdf] [--html source.html] [--out visual_audit.json]

检查：
1. 封面页只放书名/广告词/年月/品牌，不出现「每天/每周/阶段目标/三遍法」；
2. 知识卡页（含「□会」）至少 6 个矢量绘图（边框、表线、图线）且含「怎么看」；
3. 方法卡页（含「题型本质」或「子题型」）必须有 子题型/考点/方法或口诀 三列表头字段；
4. 方法卡页必须有「题型本质」「分步做」，顺序为 题型本质 → 分步做 → 例题（如出现）；
   不得出现旧称「三步法/分步解/分步算」；页内不得出现独立「口诀」卡片标题；
5. 知识卡/方法卡页内不得有重复长句（同一句口诀/字段只出现 1 次）；不得出现固定三步模板「看条件/用规则/得结果」；
6. --html 时检查内联 SVG 指纹重复、禁用深蓝 hex；
7. 输出 JSON：visual_audit.json；退出码 0 全过，1 有红项。
"""
import argparse
import hashlib
import json
import os
import re
import sys

try:
    import pymupdf
except Exception:
    import fitz as pymupdf


FORBID = ('每天', '每周', '阶段目标', '三遍法')
FORBID_HEX = ('#12306b', '#1e3a8a', '#1d4ed8', '#1e40af')
OLD_TERMS = ('三步法', '分步解', '分步算')
BAD_HEADS = ('口诀', '口诀条', '口诀拆解', '口诀默写', '口诀表格')
FIXED_STEP_TEMPLATE = ('看条件', '用规则', '得结果')


def page_text(page):
    return page.get_text('text')


def _norm(s):
    return re.sub(r'\s+', '', s)


def _dup_lines(text):
    counts = {}
    for line in text.splitlines():
        n = _norm(line)
        if '□会' in n and '□模糊' in n and '□不会' in n:
            continue  # 三态勾选格：每张卡标配，不算重复
        if len(n) >= 8:
            counts[n] = counts.get(n, 0) + 1
    return [(k, c) for k, c in counts.items() if c > 1]


def audit_pdf(path, html_path=None):
    doc = pymupdf.open(path)
    pages = []
    red = []
    for i, page in enumerate(doc):
        text = page_text(page)
        drawings = len(page.get_drawings())
        lines = [x.strip() for x in text.splitlines() if x.strip()]
        kind = 'other'
        if i == 0:
            kind = 'cover'
        elif '系统总览' in text:
            kind = 'system-overview'
        elif '学习地图' in text:
            kind = 'learning-map'
        elif '题型本质' in text or ('子题型' in text and ('方法或口诀' in text or '方法及口诀' in text)):
            kind = 'method-card'
        elif '□会' in text and ('怎么看' in text or '知识卡' in text):
            kind = 'knowledge-card'
        elif '分层练' in text:
            kind = 'practice'
        elif '复习导图' in text:
            kind = 'review-map'
        elif '易错对照表' in text:
            kind = 'review-table'
        elif '公式与结论' in text:
            kind = 'formula'
        has_howto = '怎么看' in text
        rec = dict(page=i + 1, kind=kind, drawings=drawings,
                   has_howto=has_howto, chars=len(text))
        pages.append(rec)

        if kind == 'cover' and len(doc) > 1:
            for w in FORBID:
                if w in text:
                    red.append('P%d 封面出现禁止词「%s」' % (i + 1, w))
        if kind == 'knowledge-card':
            if drawings < 6:
                red.append('P%d 知识卡矢量绘图仅 %d 个，疑似无图/表' % (i + 1, drawings))
            if not has_howto:
                red.append('P%d 知识卡缺「怎么看」' % (i + 1))
        if kind in ('knowledge-card', 'method-card'):
            for old in OLD_TERMS:
                if old in text:
                    red.append('P%d 出现 v3.8 已停用旧称「%s」' % (i + 1, old))
            if all(w in text for w in FIXED_STEP_TEMPLATE):
                red.append('P%d 出现固定三步模板「看条件/用规则/得结果」，应改为本题动作短标题' % (i + 1))
            dups = _dup_lines(text)
            if dups:
                red.append('P%d 同页重复句 %d 组（例：%s）' % (
                    i + 1, len(dups), dups[0][0][:24]))
        if kind == 'method-card':
            for key in ('子题型', '考点', '方法或口诀'):
                if key not in text:
                    red.append('P%d 方法卡缺定位表字段「%s」' % (i + 1, key))
            if '题型本质' not in text:
                red.append('P%d 方法卡缺「题型本质」' % (i + 1))
            if '分步做' not in text:
                red.append('P%d 方法卡缺「分步做」' % (i + 1))
            if '题型本质' in text and '分步做' in text:
                if text.find('题型本质') > text.find('分步做'):
                    red.append('P%d 方法卡顺序错：题型本质应在分步做之前' % (i + 1))
            if '分步做' in text:
                ex_pos = [p for p in (text.find('典型示例'), text.find('典型例题'), text.find('例题')) if p >= 0]
                if ex_pos and text.find('分步做') > min(ex_pos):
                    red.append('P%d 方法卡顺序错：分步做应在例题之前' % (i + 1))
            for ln in lines:
                if ln in BAD_HEADS:
                    red.append('P%d 出现独立「口诀」卡片标题「%s」' % (i + 1, ln))
                    break
            if drawings < 8:
                red.append('P%d 方法卡矢量绘图仅 %d 个，定位表疑似缺失' % (i + 1, drawings))

    # SVG 指纹与深蓝 hex：只在提供源 HTML 时检查
    dup = []
    hex_hits = []
    if html_path and os.path.exists(html_path):
        src = open(html_path, encoding='utf-8').read()
        clean = re.sub(r'data:image/[a-zA-Z]+;base64,[^"\']+', '', src)
        low = clean.lower()
        for hx in FORBID_HEX:
            if hx in low:
                hex_hits.append(hx)
        if hex_hits:
            red.append('禁用深蓝 hex 命中：%s' % ', '.join(hex_hits))
        svgs = re.findall(r'<svg\b.*?</svg>', clean, flags=re.S)
        seen = {}
        for s in svgs:
            norm = re.sub(r'\s+', ' ', s)
            h = hashlib.md5(norm.encode('utf-8')).hexdigest()[:10]
            seen.setdefault(h, 0)
            seen[h] += 1
        dup = [{'hash': h, 'count': c} for h, c in seen.items() if c > 1]
        if dup:
            red.append('SVG 指纹重复 %d 组' % len(dup))

    summary = {
        'pdf': os.path.abspath(path),
        'pages': len(pages),
        'cover': [p for p in pages if p['kind'] == 'cover'],
        'knowledge_cards': [p for p in pages if p['kind'] == 'knowledge-card'],
        'method_cards': [p for p in pages if p['kind'] == 'method-card'],
        'system_overviews': [p for p in pages if p['kind'] == 'system-overview'],
        'learning_maps': [p for p in pages if p['kind'] == 'learning-map'],
        'howto_pages': [p['page'] for p in pages if p['has_howto']],
        'duplicate_svgs': dup,
        'forbidden_hex': hex_hits,
        'red': red,
        'pass': not red,
        'pages_detail': pages,
    }
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdfs', nargs='+')
    ap.add_argument('--html', default=None)
    ap.add_argument('--out', default='visual_audit.json')
    args = ap.parse_args()
    results = [audit_pdf(p, args.html) for p in args.pdfs]
    with open(args.out, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    bad = 0
    for r in results:
        print('%-40s pages=%-3d cards=%-3d methods=%-3d howto=%-3d red=%d %s' % (
            os.path.basename(r['pdf']), r['pages'], len(r['knowledge_cards']),
            len(r['method_cards']), len(r['howto_pages']), len(r['red']),
            'OK' if r['pass'] else 'FAIL'))
        for x in r['red'][:12]:
            print('  - ' + x)
        if not r['pass']:
            bad += 1
    return 0 if bad == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
