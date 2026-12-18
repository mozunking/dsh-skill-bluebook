#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xaudit.py —— 安韬蓝宝书·跨册自动稽核（只读，不改 PDF）

比 check_pages.py 多管四件事：串科词、页码是否与真实页序一致、跨页承诺是否兑现、
品牌页脚是否每页都有且只一次。

用法：
    python3 xaudit.py <目录> [文件1.pdf 文件2.pdf ...]
    python3 xaudit.py .                       # 稽核当前目录下所有「非打印版、非备份」PDF
    python3 xaudit.py . --json                # 机器可读汇总

判据（全部可数）：
    [品牌]     每页「安韬蓝宝书」恰好 1 次
    [页码]     页脚「第 N 页」的 N 必须等于真实页序
    [指针]     正文「第 N 页」的 N 必须落在 1..总页数
    [承诺]     出现「见下页/下页有答案/见背面」一律报出，人工核目标页
    [串科]     出现外册学科词（按学科词表）
    [空页]     单页文字 < 40 字（可能是纯图页，人工看）

依赖：poppler-utils（pdfinfo / pdftotext）
"""
import json
import os
import re
import subprocess
import sys

BRAND = '安韬蓝宝书'

# 学科词表：本册不该出现的他科词（同科同义不列）
LEX = {
    '语文': ['历史年代', '朝代更替', '细胞壁', '经纬网', '函数图像', '语法填空', '阅读A篇', '一元一次方程'],
    '数学': ['历史年代', '朝代更替', '细胞壁', '经纬网', '语法填空', '阅读A篇', '文言文', '古诗默写'],
    '英语': ['历史年代', '朝代更替', '细胞壁', '经纬网', '函数图像', '文言文', '古诗默写'],
    '道法': ['历史年代', '朝代更替', '细胞壁', '经纬网', '函数图像', '语法填空', '文言文'],
    '历史': ['细胞壁', '经纬网', '函数图像', '语法填空', '阅读A篇', '古诗默写', '小数加减'],
    '地理': ['细胞壁', '函数图像', '语法填空', '阅读A篇', '古诗默写', '小数加减', '文言文'],
    '生物': ['历史年代', '朝代更替', '函数图像', '经纬网', '语法填空', '阅读A篇', '古诗默写'],
}
SUBJECTS = list(LEX)

PROMISE = re.compile(r'(见下页|见背面|下页有答案|后面有答案|详见附录|翻回上一页)')
PTR = re.compile(r'第\s*(\d+)\s*页')
FOOT_PTR = re.compile(r'第\s*(\d+)\s*页')


def guess_subject(name):
    for s in SUBJECTS:
        if s in name:
            return s
    return None


def pdf_pages(path):
    out = subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', out)
    return int(m.group(1)) if m else 0


def page_text(path, i):
    r = subprocess.run(['pdftotext', '-f', str(i), '-l', str(i), path, '-'],
                       capture_output=True, text=True)
    return r.stdout or ''


def audit(path):
    total = pdf_pages(path)
    name = os.path.basename(path)
    sub = guess_subject(name)
    texts = [page_text(path, i) for i in range(1, total + 1)]
    issues = []

    # 品牌
    miss = [i + 1 for i, t in enumerate(texts) if BRAND not in t]
    dup = [i + 1 for i, t in enumerate(texts) if t.count(BRAND) > 1]
    if miss:
        issues.append(('品牌缺', f'p{miss}'))
    if dup:
        issues.append(('品牌重', f'p{dup}'))

    # 页码与真实页序
    for i, t in enumerate(texts, 1):
        nums = [int(x) for x in FOOT_PTR.findall(t)]
        # 封面只放书名＋年月，不印页码；其余页必须印对。
        cover = (i == 1 and not nums and '2026 年' in t
                 and ('系统知识册' in t or '题型方法册' in t))
        if i not in nums and not cover:
            issues.append(('页码不符', f'p{i} 页内出现的页码={nums}'))

    # 指针越界
    for i, t in enumerate(texts, 1):
        for n in set(int(x) for x in PTR.findall(t)):
            if n < 1 or n > total:
                issues.append(('指针越界', f'p{i} 指向第 {n} 页（全册 {total} 页）'))

    # 承诺
    for i, t in enumerate(texts, 1):
        for m in PROMISE.finditer(t):
            issues.append(('待核承诺', f'p{i}: {m.group(1)}'))

    # 串科
    if sub:
        for w in LEX[sub]:
            hits = [i + 1 for i, t in enumerate(texts) if w in t]
            if hits:
                issues.append(('串科', f'{w} -> p{hits}'))

    # 空页（封面只放书名＋年月，不算空页）
    thin = [(i + 1, len(t.strip())) for i, t in enumerate(texts)
            if len(t.strip()) < 40
            and not (i == 0 and '2026 年' in t and ('系统知识册' in t or '题型方法册' in t))]
    if thin:
        issues.append(('文字过少', str(thin)))

    return dict(file=name, pages=total, subject=sub or '?', issues=issues,
                brand_ok=not miss, ptr_ok=not any(k == '指针越界' for k, _ in issues))


def main(argv):
    as_json = '--json' in argv
    argv = [a for a in argv if a != '--json']
    d = argv[0] if argv else '.'
    files = argv[1:]
    if not files:
        files = sorted(f for f in os.listdir(d)
                       if f.lower().endswith('.pdf')
                       and '打印版' not in f and not f.startswith(('备份', '_')))
    rows = []
    for f in files:
        p = f if os.path.isabs(f) else os.path.join(d, f)
        if not os.path.exists(p):
            print('!! 缺文件', p)
            continue
        r = audit(p)
        rows.append(r)
        if not as_json:
            flag = 'OK ' if not r['issues'] else 'NG '
            print(f"{flag}{r['file']}  页数={r['pages']} 学科={r['subject']} 问题={len(r['issues'])}")
            for k, v in r['issues']:
                print(f'     [{k}] {v}')
    bad = [r for r in rows if r['issues']]
    print(f'\n合计 {len(rows)} 本，有问题 {len(bad)} 本' + ('（全过）' if not bad else ''))
    if as_json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
    return 0 if not bad else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
