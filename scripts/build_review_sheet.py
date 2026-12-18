#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""间隔复习表（1·2·4·7·15·30·60 天）——替代原「21 天」固定天数版
依据：艾宾浩斯遗忘曲线 / FSRS（Anki 33.5k★、fsrs4anki 4.2k★ 的排期思想）
用法: python3 build_review_sheet.py [输出.pdf]
"""
import sys

from weasyprint import HTML

NODES = [
    ('D1', '当天', '第一次读完', '勾一遍：会 / 模糊 / 不会'),
    ('D2', '+1 天', '只翻昨天标模糊、不会的', '重读卡＋做卡下小练 2 题'),
    ('D4', '+2 天', '上一轮没解决的', '遮住答案自说一遍，说不出的抄一遍'),
    ('D7', '+3 天', '本轮全部「不会」', '看例题→抄答案→默写'),
    ('D15', '+8 天', '整单元抽 5 张卡', '乱序抽卡，答不上来的打回 D1'),
    ('D30', '+15 天', '本册「模糊」集中页', '做该页自测题，错题记到错题本'),
    ('D60', '+30 天', '考前总回看', '只看「不会」；能讲给家长听就改「模糊」'),
]

PAGE = """
<div class="page">
  <div class="tag">安韬蓝宝书 · 配套工具</div>
  <div class="pgno">第 1 页 / 共 1 页</div>
  <h1>间隔复习表 <span class="sub">按遗忘曲线排，不按天数拍脑袋</span></h1>

  <div class="lead">用法：一张表管一册。每次<b>只复习标了「模糊／不会」的卡</b>，会的跳过——这是省时间的关键。
    为什么是 1·2·4·7·15·30·60 天：这是艾宾浩斯遗忘曲线的复习点（FSRS / Anki 排期同源），
    在「快要忘掉」的那一刻复习，记忆留存最久；固定每天重读一遍，效率只有它的三分之一。</div>

  <table class="tbl">
    <tr><th>节点</th><th>距上次</th><th>这次看什么</th><th>怎么回炉（照做）</th>
        <th>会</th><th>模糊</th><th>不会</th><th>日期</th><th>完成</th></tr>
    {ROWS}
  </table>

  <div class="two">
    <div class="box">
      <h3>三条硬规矩</h3>
      <table class="mini">
        <tr><td class="kk">不重读</td><td>「会」的卡<b>不再重看</b>；重看会的＝浪费时间，也是刷题式假努力</td></tr>
        <tr><td class="kk">回退档</td><td>哪天标了「模糊」，下次复习<b>回到上一档</b>（D15→D7），别硬往前推</td></tr>
        <tr><td class="kk">三连不会</td><td>同一张卡连续 3 次「不会」＝<b>概念没懂</b>，回去看例题或课本，不是多刷题能解决的</td></tr>
      </table>
    </div>
    <div class="box">
      <h3>一轮只要 20 分钟</h3>
      <ol class="mini2">
        <li>翻到本次要看的页（老师已按「模糊／不会」标好）</li>
        <li>遮住答案，自己说一遍；说不出的重新判三态</li>
        <li>做卡下小练 1–2 题，错了在题号旁画 ✗</li>
        <li>填上面三个数字，写下次日期，收工</li>
      </ol>
      <div class="note">一轮不超过 25 分钟，超了就是范围选大了——宁少勿多，明天还要来。</div>
    </div>
  </div>


  <h2>分单元进度表（每复习完一个单元，在对应格打勾）</h2>
  <table class="tbl grid">
    <tr><th>单元 / 章</th><th>页码</th><th>D1</th><th>D2</th><th>D4</th><th>D7</th><th>D15</th><th>D30</th><th>D60</th><th>最后剩下「不会」</th></tr>
    {GRID}
  </table>
  <div class="foot">安韬蓝宝书 ｜ 间隔复习表 ｜ 第 1 页 ｜ 排期依据：艾宾浩斯遗忘曲线 / FSRS（MIT）</div>
</div>
"""


GRID_ROWS = ['第一单元', '第二单元', '第三单元', '第四单元', '第五单元', '第六单元', '第七单元', '第八单元', '综合实践', '全册总复']

ROW = ('<tr><td class="d">{d}</td><td class="g">{g}</td><td class="sc">{sc}</td>'
       '<td class="act">{act}</td><td class="n"></td><td class="n"></td><td class="n"></td>'
       '<td class="dt"></td><td class="ck">□</td></tr>')

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family:"ZTEZhengYuan","DejaVu Sans",sans-serif; color:#1d2b3a; }
.page { width:210mm; height:279mm; padding:9mm 9mm 14mm; position:relative; overflow:hidden; }
.tag { position:absolute; left:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; border:1px solid #cfe0f0;
       background:#f2f7fc; border-radius:4px; padding:1px 5px; }
.pgno { position:absolute; right:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; }
h1 { margin:11mm 0 2mm; font-size:17pt; color:#17466f; }
h1 .sub { font-size:9pt; color:#6c8299; font-weight:normal; margin-left:4mm; }
.lead { font-size:8.4pt; line-height:1.55; color:#33475b; background:#f6fafe; border:1px solid #dbe8f4;
        border-left:3px solid #3f7fbf; border-radius:4px; padding:2mm 3mm; margin-bottom:2.6mm; }
table.tbl { width:100%; border-collapse:collapse; font-size:7.8pt; }
table.tbl th { background:#eaf2fa; color:#17466f; font-size:7.3pt; padding:1.1mm 1mm; border:1px solid #cfe0f0; }
table.tbl td { border:1px solid #dbe8f4; height:8.2mm; padding:.6mm 1mm; }
td.d { text-align:center; font-weight:bold; color:#17466f; width:11mm; }
td.g { width:13mm; text-align:center; color:#5b7ea6; }
td.sc { width:42mm; } td.act { font-size:7.1pt; color:#4a6278; width:62mm; }
td.n { width:9mm; } td.dt { width:18mm; } td.ck { width:9mm; text-align:center; color:#8595ab; }
table.tbl tr:nth-child(even) td { background:#fbfdff; }\nh2 { font-size:10.5pt; color:#17466f; margin:4mm 0 1.6mm; border-left:3px solid #3f7fbf; padding-left:2mm; }\ntable.grid td { height:7.4mm; }\ntd.gu { font-weight:bold; color:#17466f; width:26mm; }\ntable.grid td.ck { width:11mm; }
.two { display:flex; gap:3mm; margin-top:4mm; }
.box { flex:1; border:1px solid #dbe8f4; border-radius:5px; padding:2mm 2.6mm; background:#fbfdff; }
.box h3 { margin:0 0 1.4mm; font-size:8.8pt; color:#17466f; }
table.mini { width:100%; border-collapse:collapse; font-size:7.7pt; }
table.mini td { border-bottom:1px dashed #e2ecf6; padding:1.2mm 1mm; vertical-align:top; line-height:1.5; }
td.kk { width:14mm; font-weight:bold; color:#17466f; text-align:center; }
.mini2 { margin:0; padding-left:4.4mm; font-size:7.8pt; line-height:1.75; }
.note { font-size:7.2pt; color:#6c8299; margin-top:1.2mm; line-height:1.45; }
.foot { position:absolute; left:9mm; right:9mm; bottom:4.5mm; font-size:7.4pt; color:#5b7ea6;
        border-top:1px solid #dbe8f4; padding-top:1.4mm; }
"""

rows = '\n    '.join(ROW.format(d=n[0], g=n[1], sc=n[2], act=n[3]) for n in NODES)
grid = '\n    '.join('<tr><td class="gu">%s</td><td></td>' % u + '<td class="ck">□</td>'*7 + '<td></td></tr>' for u in GRID_ROWS)

html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>' + CSS +
        '</style></head><body>' + PAGE.replace('{ROWS}', rows).replace('{GRID}', grid) + '</body></html>')

out = sys.argv[1] if len(sys.argv) > 1 else '安韬蓝宝书-间隔复习表.pdf'
HTML(string=html).write_pdf(out)
print('OK', out)
