#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""21 天三态回炉表（单页 A4，配合安韬蓝宝书知识册用）
用法: python3 build_21day.py [输出.pdf]
"""
import sys
from weasyprint import HTML

PAGE = """
<div class="page">
  <div class="tag">安韬蓝宝书 · 配套工具</div>
  <div class="pgno">第 1 页 / 共 1 页</div>
  <h1>21 天三态回炉表 <span class="sub">知识册过一遍不算会，三态回炉才算</span></h1>

  <div class="lead">用法：每天用 20–25 分钟，翻知识册里 2–3 页，把每张卡右上角的
    <span class="c on">会</span><span class="c mid">模糊</span><span class="c off">不会</span>
    重新判一次，填在下面。只回炉「模糊」和「不会」，会的不用重看——这是省时间的关键。</div>

  <table class="tbl">
    <tr><th>天</th><th>日期</th><th>科目·页码</th><th>会</th><th>模糊</th><th>不会</th><th>今天怎么回炉（勾一个）</th><th>明天先看</th></tr>
    {ROWS}
  </table>

  <div class="two">
    <div class="box">
      <h3>三种标记对应的动作（照做，不要自己想）</h3>
      <table class="mini">
        <tr><td class="kk">会</td><td>合上书能说出定义／能默出公式 → 打勾，本轮不再看</td></tr>
        <tr><td class="kk">模糊</td><td>说得出大概、细节卡住 → 重读该卡 1 遍＋做卡下小练 2 题，第二天再判一次</td></tr>
        <tr><td class="kk">不会</td><td>完全没印象 → 先看例题，再抄一遍答案，再默写；同一张卡连续 3 天标「不会」＝回去补课，不是刷题能解决的</td></tr>
      </table>
    </div>
    <div class="box">
      <h3>每周日 10 分钟：三问复盘</h3>
      <ol class="mini2">
        <li>本周「不会」最多的是哪一页？<span class="line"></span></li>
        <li>那一页是概念没懂还是没记住？（不懂→看例题；没记住→多默一遍）</li>
        <li>下周先补哪一页？<span class="line"></span></li>
      </ol>
      <div class="note">第 7 / 14 / 21 天各做一次，写在页边。三周下来「不会」还剩几页，就是考前真正要攻的地方。</div>
    </div>
  </div>

  <div class="foot">安韬蓝宝书 ｜ 21 天三态回炉表 ｜ 第 1 页 ｜ 复印 3 份够用一学期</div>
</div>
"""

ROW = ('<tr><td class="d">{d}</td><td class="dt"></td><td class="sc"></td>'
       '<td class="n"></td><td class="n"></td><td class="n"></td>'
       '<td class="act">□ 重读　□ 做小练　□ 抄答案　□ 默写</td><td class="nx"></td></tr>')

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family:"ZTEZhengYuan","DejaVu Sans",sans-serif; color:#1d2b3a; }
.page { width:210mm; height:279mm; padding:9mm 9mm 12mm; position:relative; overflow:hidden; }
.tag { position:absolute; left:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; border:1px solid #cfe0f0;
       background:#f2f7fc; border-radius:4px; padding:1px 5px; }
.pgno { position:absolute; right:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; }
h1 { margin:11mm 0 2mm; font-size:17pt; color:#17466f; letter-spacing:.5px; }
h1 .sub { font-size:9pt; color:#6c8299; font-weight:normal; margin-left:4mm; }
.lead { font-size:8.4pt; line-height:1.55; color:#33475b; background:#f6fafe; border:1px solid #dbe8f4;
        border-left:3px solid #3f7fbf; border-radius:4px; padding:2mm 3mm; margin-bottom:2.6mm; }
.c { display:inline-block; font-size:7pt; border:1px solid #c9d6e6; border-radius:3px; padding:0 3px; margin:0 1px; }
.c.on { color:#1c7a4a; border-color:#9fd6b8; background:#eefaf3; }
.c.mid { color:#9a6b10; border-color:#e6d29a; background:#fdf8ea; }
.c.off { color:#a33a3a; border-color:#e6b0b0; background:#fdf0f0; }
table.tbl { width:100%; border-collapse:collapse; font-size:7.9pt; }
table.tbl th { background:#eaf2fa; color:#17466f; font-size:7.6pt; padding:1.1mm 1mm; border:1px solid #cfe0f0; }
table.tbl td { border:1px solid #dbe8f4; height:8.1mm; padding:.6mm 1mm; }
td.d { text-align:center; color:#17466f; font-weight:bold; width:9mm; }
td.dt { width:17mm; } td.sc { width:38mm; }
td.n { width:11mm; } td.act { font-size:7.1pt; color:#4a6278; width:56mm; } td.nx { width:20mm; }
table.tbl tr:nth-child(even) td { background:#fbfdff; }
.two { display:flex; gap:3mm; margin-top:3mm; }
.box { flex:1; border:1px solid #dbe8f4; border-radius:5px; padding:2mm 2.6mm; background:#fbfdff; }
.box h3 { margin:0 0 1.4mm; font-size:8.8pt; color:#17466f; }
table.mini { width:100%; border-collapse:collapse; font-size:7.6pt; }
table.mini td { border-bottom:1px dashed #e2ecf6; padding:1.1mm 1mm; vertical-align:top; line-height:1.45; }
td.kk { width:12mm; font-weight:bold; color:#17466f; text-align:center; }
.mini2 { margin:0; padding-left:4.4mm; font-size:7.7pt; line-height:1.75; }
.line { display:inline-block; width:26mm; border-bottom:1px solid #9fb6cd; margin-left:2mm; }
.note { font-size:7.2pt; color:#6c8299; margin-top:1.2mm; line-height:1.45; }
.foot { position:absolute; left:9mm; right:9mm; bottom:4.5mm; font-size:7.4pt; color:#5b7ea6;
        border-top:1px solid #dbe8f4; padding-top:1.4mm; }
"""

html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<style>' + CSS + '</style></head><body>'
        + PAGE.replace('{ROWS}', '\n'.join(ROW.replace('{d}', str(i)) for i in range(1, 22)))
        + '</body></html>')

out = sys.argv[1] if len(sys.argv) > 1 else '安韬蓝宝书-21天三态回炉表.pdf'
HTML(string=html).write_pdf(out)
print('OK', out)
