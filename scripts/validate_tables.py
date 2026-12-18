#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""validate_tables.py —— 蓝宝书构建期表格断言（只读）

抓出「表头 4 列、正文 3 列」这类错位：每一行 <td>/<th> 数量必须一致。
构建器在写 PDF 之前调用 validate_tables(html)，不一致立即失败；
也可以命令行单独查已生成的 HTML。

用法：
    python3 validate_tables.py page.html [more.html ...]
    python3 validate_tables.py --dir out_html/
    python3 validate_tables.py --selftest
"""
import argparse
import json
import os
import re
import sys


def table_cells(table_html):
    """返回每行的单元格数；忽略嵌套表格，避免子表干扰父表行计数。"""
    rows = re.findall(r'<tr\b.*?</tr>', table_html, re.S)
    counts = []
    for row in rows:
        row = re.sub(r'<table\b.*?</table>', '', row, flags=re.S)
        counts.append(len(re.findall(r'<(?:td|th)\b', row, re.I)))
    return counts


def validate_tables(doc):
    """逐表校验列数；不一致抛 ValueError（带表序号和每行计数）。"""
    tables = list(re.finditer(r'<table\b.*?</table>', doc, re.S | re.I))
    for i, m in enumerate(tables, 1):
        counts = table_cells(m.group(0))
        if counts and len(set(counts)) > 1:
            raise ValueError('表格 %d 列数不一致：%s' % (i, counts))
    return len(tables)


def scan_file(path):
    try:
        with open(path, encoding='utf-8') as f:
            doc = f.read()
    except UnicodeDecodeError:
        return {'file': path, 'ok': False, 'tables': 0,
                'error': '非 UTF-8 文本（跳过）'}
    try:
        n = validate_tables(doc)
    except ValueError as e:
        return {'file': path, 'ok': False, 'tables': -1, 'error': str(e)}
    return {'file': path, 'ok': True, 'tables': n, 'error': ''}


def selftest():
    good = ('<table><tr><th>项目</th><th>直线</th><th>射线</th></tr>'
            '<tr><td>端点</td><td>2</td><td>1</td></tr></table>')
    bad = ('<table><tr><th>项目</th><th>直线</th><th>射线</th></tr>'
           '<tr><td>端点</td><td>2</td></tr></table>')
    assert validate_tables(good) == 1
    try:
        validate_tables(bad)
    except ValueError:
        pass
    else:
        raise SystemExit('selftest 失败：错列表格未报错')
    print('selftest OK：正例 1 表通过，错例 1 表报错')


def main(argv=None):
    ap = argparse.ArgumentParser(description='校验 HTML 表格每行单元格数一致')
    ap.add_argument('files', nargs='*', help='HTML 文件')
    ap.add_argument('--dir', help='递归扫描目录内的 .html/.htm')
    ap.add_argument('--json', action='store_true', help='输出 JSON')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        selftest()
        return 0
    files = list(a.files)
    if a.dir:
        for root, _dirs, names in os.walk(a.dir):
            for n in names:
                if n.lower().endswith(('.html', '.htm')):
                    files.append(os.path.join(root, n))
    if not files:
        ap.print_help()
        return 2
    results = [scan_file(p) for p in files]
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            if r['ok']:
                print('OK   %s  tables=%d' % (r['file'], r['tables']))
            else:
                print('FAIL %s  %s' % (r['file'], r['error']))
    return 0 if all(r['ok'] for r in results) else 1


if __name__ == '__main__':
    sys.exit(main())
