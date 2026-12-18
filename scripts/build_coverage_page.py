#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成《课标覆盖对照表》两页 A4（打印插入页）
数据源：cn-math-taxonomy（10.9k★，4412 知识点 / 1039 条课标条目，CC BY-NC 4.0）
"""
import io
import json
import sys

from weasyprint import HTML

DATA = json.load(io.open('/tmp/coverage.json', encoding='utf-8'))

CN = {'七上': '七年级上', '三上': '三年级上'}


def rows():
    out = []
    for d in DATA:
        stem = d['stem'].replace('（安韬蓝宝书）', '')
        grade = '七年级上' if stem.startswith('七上') else '三年级上'
        kind = '题型库' if '题型库' in stem else '知识册'
        sub = stem.replace('七上', '').replace('三上', '')
        sub = sub.split('统编版')[0].split('北京版')[0].split('北师大版')[0]
        sub = sub.split('中图版')[0].split('外研版')[0].replace('全覆盖知识册', '').replace('全覆盖题型库', '')
        sub = sub.replace('数学', '数学').replace('（按单元）', '')
        ver = ''
        for v in ('统编版', '北京版', '北师大版', '中图版', '外研版三起点'):
            if v in stem:
                ver = v
                break
        rate = (d['hit'] / d['n'] * 100) if d['n'] else 0
        out.append(f"<tr><td>{grade}</td><td>{sub}</td><td>{ver}</td><td>{kind}</td>"
                   f"<td class='n'>{d['n']}</td><td class='n'>{d['hit']}</td>"
                   f"<td class='n'>{len(d['miss'])}</td><td class='n'>{rate:.0f}%</td></tr>")
    return '\n'.join(out)



def top4():
    ds = sorted(DATA, key=lambda d: -len(d['miss']))[:4]
    out = []
    for d in ds:
        stem = d['stem'].replace('（安韬蓝宝书）', '')
        names = '、'.join(d['miss'][:6])
        out.append(f"<tr><td>{stem}</td><td class='n'>{d['n']}</td><td class='n'>{len(d['miss'])}</td><td>{names}</td></tr>")
    return '\n    '.join(out)


def cand():
    out = []
    for d in DATA:
        stem = d['stem'].replace('（安韬蓝宝书）', '')
        if not any(k in stem for k in ('语文', '道法', '历史')) or '题型库' in stem:
            continue
        for m in d['miss'][:5]:
            where = '该单元页内搜同义表述' if '课标' not in m else '册子目录逐页搜'
            out.append(f"<tr><td>{stem.replace('统编版全覆盖知识册', '')}</td><td>{m}</td>"
                       f"<td>{where}</td><td>□ 已覆盖　□ 本册不涉及　□ 需补</td></tr>")
    return '\n      '.join(out)


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family:"ZTEZhengYuan","DejaVu Sans",sans-serif; color:#1d2b3a; }
.page { width:210mm; height:279mm; padding:9mm 9mm 24mm; position:relative; overflow:hidden; }
.tag { position:absolute; left:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; border:1px solid #cfe0f0;
       background:#f2f7fc; border-radius:4px; padding:1px 5px; }
.pgno { position:absolute; right:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; }
h1 { margin:11mm 0 2mm; font-size:16pt; color:#17466f; }
h1 .sub { font-size:8.6pt; color:#6c8299; font-weight:normal; margin-left:4mm; }
.lead { font-size:8.2pt; line-height:1.55; color:#33475b; background:#f6fafe; border:1px solid #dbe8f4;
        border-left:3px solid #3f7fbf; border-radius:4px; padding:2mm 3mm; margin-bottom:2.4mm; }
table { width:100%; border-collapse:collapse; font-size:7.8pt; }
th { background:#eaf2fa; color:#17466f; font-size:7.4pt; padding:1.1mm 1mm; border:1px solid #cfe0f0; }
td { border:1px solid #dbe8f4; padding:0.7mm 1mm; height:6.4mm; }
td.n { text-align:center; }
tr:nth-child(even) td { background:#fbfdff; }
h2 { font-size:10.5pt; color:#17466f; margin:4mm 0 1.6mm; border-left:3px solid #3f7fbf; padding-left:2mm; }
.box { border:1px solid #dbe8f4; border-radius:5px; padding:2mm 2.6mm; background:#fbfdff; margin-bottom:2.4mm; }
.box h3 { margin:0 0 1.2mm; font-size:8.8pt; color:#17466f; }
.box p, .box li { font-size:7.7pt; line-height:1.45; margin:0.6mm 0; }
.box ul, .box ol { margin:0; padding-left:4.4mm; }
.foot { position:absolute; left:9mm; right:9mm; bottom:4.5mm; font-size:7.4pt; color:#5b7ea6;
        border-top:1px solid #dbe8f4; padding-top:1.4mm; }
"""

PAGE1 = f"""
<div class="page">
  <div class="tag">安韬蓝宝书 · 课标对照</div>
  <div class="pgno">第 1 页 / 共 2 页</div>
  <h1>课标覆盖对照表 <span class="sub">20 本册子 vs 2022 版课标知识点</span></h1>
  <div class="lead">数据源：<b>cn-math-taxonomy</b>（10.9k★，4412 个知识点 / 1039 条课标条目，对齐《义务教育课程标准（2022 年版）》，
    CC BY-NC 4.0，仅作对照与署名引用）。「命中」＝册内文字能对上该知识点名；「待核」＝对不上，但<b>不等于漏</b>——
    多数是叫法不同（如课标写"把初中安排写成可执行计划"，册子写"规划初中生活"），或是别的教材版本才有的章节。</div>
  <table>
    <tr><th>学段</th><th>科目</th><th>教材</th><th>册型</th><th>课标知识点</th><th>册内命中</th><th>待核</th><th>命中率</th></tr>
    {rows()}
  </table>
  <h2>待核最多的四本（先从这里翻）</h2>
  <table>
    <tr><th>册子</th><th>课标知识点</th><th>待核</th><th>待核里的前 6 个名字（拿去册子里搜同义词）</th></tr>
    {top4()}
  </table>
  <div class="box" style="margin-top:2.4mm">
    <h3>三个口径，先对齐再读表</h3>
    <ul>
      <li><b>「课标知识点」</b>是该学科该年级该学期的全部课标条目数，不是"这本书应该有的页数"。</li>
      <li><b>「命中」</b>按册内文字匹配，同义词、近义表述、图表里写的都算命中。</li>
      <li><b>「待核」</b>只是线索清单，<b>不是错误清单</b>；复核完请在第 2 页的流程里逐条划掉。</li>
    </ul>
  </div>
  <div class="foot">安韬蓝宝书 ｜ 课标覆盖对照表 ｜ 第 1 页 ｜ 数据源 cn-math-taxonomy（CC BY-NC 4.0）</div>
</div>
"""

PAGE2 = f"""
<div class="page">
  <div class="tag">安韬蓝宝书 · 课标对照</div>
  <div class="pgno">第 2 页 / 共 2 页</div>
  <h1>怎么读这张表 <span class="sub">别把「待核」当成「漏了」</span></h1>

  <div class="box">
    <h3>一、这张表能回答什么</h3>
    <ul>
      <li><b>覆盖广度</b>：这本册子对上了多少条课标知识点，心里有数。</li>
      <li><b>找漏的线索</b>：「待核」列里的名字，逐条去翻册子，翻到了就是叫法不同，翻不到才是真漏。</li>
      <li><b>不能回答</b>：不能说明「孩子掌握了多少」，也不能预测分数——它只量书，不量人。</li>
    </ul>
  </div>

  <div class="box">
    <h3>二、已知的三个「假缺口」（教材版本不同，不是漏）</h3>
    <ul>
      <li><b>地理</b>：图谱按人教编，七上有「大洲和大洋／世界的气候」；我们用<b>中图版</b>（地球的宇宙环境／地球和地图／中国疆域人口／中国自然环境）。</li>
      <li><b>生物</b>：图谱七上有「藻类／鱼／鸟／哺乳动物」，那是人教七上；<b>北京版</b>七上是「认识生命／营养和运输」。</li>
      <li><b>数学</b>：图谱三上有「分数的初步认识／倍的认识」；<b>北师大版</b>三上不含这两章（在别的年级）。</li>
    </ul>
  </div>

  <div class="box">
    <h3>三、真缺口怎么处理（四步，不许跳）</h3>
    <ol>
      <li><b>先翻册子</b>：拿「待核」里的名字去册子里搜同义词，命中就划掉。</li>
      <li><b>再判版本</b>：这套教材这个年级到底有没有这一章？查课本目录或教参目录，没有就标「本册不涉及」。</li>
      <li><b>同版本才补</b>：确实该有而没有，补在<b>对应单元页内</b>（压冗余、不新增章节、不超纲）。</li>
      <li><b>补完复扫</b>：重跑三道闸门（版式／跨册／压字），并把页码指针一起改。</li>
    </ol>
  </div>

  <div class="box">
    <h3>四、这份数据的使用边界</h3>
    <ul>
      <li>知识图谱是<b>第三方个人项目</b>，只用来「找线索」，不改其数据、不打包分发。</li>
      <li>许可为 <b>CC BY-NC 4.0</b>：个人学习/教学可用并须署名，<b>商业用途需单独授权</b>。</li>
      <li>未取得<b>北京中考考试说明</b>，本表对齐的是国家课标，<b>不能</b>替代考试说明与北京卷频次。</li>
    </ul>
  </div>

  <div class="box">
    <h3>五、同版本三科（人教统编）的待核候选，先核这 12 条</h3>
    <table style="margin-top:1mm">
      <tr><th>册</th><th>待核名字</th><th>先翻哪里</th><th>结论（打勾）</th></tr>
      {cand()}
    </table>
  </div>
  <div class="foot">安韬蓝宝书 ｜ 课标覆盖对照表 ｜ 第 2 页 ｜ 2026-12-13 生成</div>
</div>
"""

html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>' + CSS +
        '</style></head><body>' + PAGE1 + PAGE2 + '</body></html>')

out = sys.argv[1] if len(sys.argv) > 1 else '安韬蓝宝书-课标覆盖对照表.pdf'
HTML(string=html).write_pdf(out)
print('OK', out)
