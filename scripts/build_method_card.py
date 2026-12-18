#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""学习方法卡（2 页 A4）：把知乎/公众号上被反复验证的学习法，落到这套册子上
来源：费曼学习法、康奈尔笔记、SQ3R、番茄工作法、思维导图；错题本三色与归因四问（知乎高赞共识）
"""
import sys

from weasyprint import HTML

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin:0; font-family:"ZTEZhengYuan","DejaVu Sans",sans-serif; color:#1d2b3a; }
.page { width:210mm; height:279mm; padding:9mm 9mm 18mm; position:relative; overflow:hidden; }
.tag { position:absolute; left:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; border:1px solid #cfe0f0;
       background:#f2f7fc; border-radius:4px; padding:1px 5px; }
.pgno { position:absolute; right:9mm; top:9mm; font-size:7.6pt; color:#5b7ea6; }
h1 { margin:11mm 0 2mm; font-size:16.5pt; color:#17466f; }
h1 .sub { font-size:8.6pt; color:#6c8299; font-weight:normal; margin-left:4mm; }
.lead { font-size:8.2pt; line-height:1.5; color:#33475b; background:#f6fafe; border:1px solid #dbe8f4;
        border-left:3px solid #3f7fbf; border-radius:4px; padding:2mm 3mm; margin-bottom:2.4mm; }
table { width:100%; border-collapse:collapse; font-size:7.8pt; }
th { background:#eaf2fa; color:#17466f; font-size:7.4pt; padding:1.1mm 1mm; border:1px solid #cfe0f0; text-align:left; }
td { border:1px solid #dbe8f4; padding:1mm 1.2mm; vertical-align:top; line-height:1.5; }
td.m { font-weight:bold; color:#17466f; width:26mm; }
td.w { width:56mm; color:#3f5a75; }
tr:nth-child(even) td { background:#fbfdff; }
h2 { font-size:10.5pt; color:#17466f; margin:3.6mm 0 1.4mm; border-left:3px solid #3f7fbf; padding-left:2mm; }
.box { border:1px solid #dbe8f4; border-radius:5px; padding:2mm 2.6mm; background:#fbfdff; margin-bottom:2.2mm; }
.box h3 { margin:0 0 1.2mm; font-size:8.8pt; color:#17466f; }
.box p, .box li { font-size:7.8pt; line-height:1.55; margin:0.5mm 0; }
.box ul, .box ol { margin:0; padding-left:4.4mm; }
.two { display:flex; gap:3mm; }
.two > div { flex:1; }
.foot { position:absolute; left:9mm; right:9mm; bottom:4.5mm; font-size:7.4pt; color:#5b7ea6;
        border-top:1px solid #dbe8f4; padding-top:1.4mm; }
"""

P1 = """
<div class="page">
  <div class="tag">安韬蓝宝书 · 使用方法卡</div>
  <div class="pgno">第 1 页 / 共 2 页</div>
  <h1>五个被反复验证的学习法 <span class="sub">不是让你多学，是让你少做无用功</span></h1>
  <div class="lead">知乎、公众号上讲学习方法的长文，翻来覆去就这几套：费曼、康奈尔、SQ3R、番茄、思维导图。
    但「知道方法」和「做出来」是两件事——下表第三列写的是<b>在这套册子上具体怎么落地</b>，照着做就行，不用再想。</div>

  <table>
    <tr><th>方法</th><th>一句话本质</th><th>在这套册子上怎么落地</th></tr>
    <tr><td class="m">费曼学习法</td><td>能讲明白才算学会</td>
        <td class="w">每页底部「自测」：合上书，用自己的话讲给家长听。讲着卡住的地方＝没学会，回去看那一张卡，再讲一遍。讲不通别往下翻。</td></tr>
    <tr><td class="m">康奈尔笔记</td><td>左线索、右笔记、下总结</td>
        <td class="w">知识册每张卡右侧的「考点／坑」就是线索列，下面是总结位；复习时<b>遮住右边只看线索</b>，能说出内容才叫会。</td></tr>
    <tr><td class="m">SQ3R</td><td>浏览→提问→精读→复述→复习</td>
        <td class="w">用单元页走一遍：先看标题与三态格（浏览）→ 把标题变成问题（提问）→ 读卡片（精读）→ 说一下（复述）→ 隔几天回看（复习，用间隔复习表）。</td></tr>
    <tr><td class="m">番茄工作法</td><td>25 分钟只做一件事</td>
        <td class="w">一次只处理<b>一个单元页</b>，25 分钟到了就停；停之前用 30 秒标三态。四个番茄后休息 15 分钟，别再刷难题。</td></tr>
    <tr><td class="m">思维导图</td><td>把散点连成结构</td>
        <td class="w">不另画——每册开头的「单元总表／知识地图」就是导图；合上导图默写目录，写不出的那一支就是薄弱单元。</td></tr>
  </table>

  <h2>为什么这几条值得照做（网络共识背后的道理）</h2>
  <div class="two">
    <div class="box">
      <h3>三个反复出现的判断</h3>
      <ul>
        <li><b>「用体力勤奋掩盖思维懒惰」</b>——抄十遍笔记，不如讲一遍。所以这套册子把「讲」放在自测里。</li>
        <li><b>差距不在时长，在每分钟的深度</b>——所以三态格逼你当场判断，而不是"看过了"就算过。</li>
        <li><b>复习要卡在快忘的时候</b>——所以回炉用 1·2·4·7·15·30 天，不是每天重读。</li>
      </ul>
    </div>
    <div class="box">
      <h3>反着来的三种"假努力"</h3>
      <ul>
        <li>把「会的」又看一遍（舒服但没用）</li>
        <li>错题只抄不想（抄完还是不会）</li>
        <li>一次学三科切换（每科都没进入状态）</li>
      </ul>
    </div>
  </div>


  <h2>一周怎么排（每天 20–25 分钟，不用加时）</h2>
  <table>
    <tr><th>周几</th><th>做什么</th><th>时长</th><th>做完的判据</th></tr>
    <tr><td class="m">周一</td><td>新单元页 1 页：读卡＋当场标三态</td><td>25 分钟</td><td>该页三态格全部有勾</td></tr>
    <tr><td class="m">周二</td><td>只回炉周一的「模糊／不会」</td><td>20 分钟</td><td>能讲给家长听一遍</td></tr>
    <tr><td class="m">周三</td><td>新单元页 1 页＋做卡下小练</td><td>25 分钟</td><td>小练错题抄进错题页</td></tr>
    <tr><td class="m">周四</td><td>题型库 1 页（限时 10–15 分钟）</td><td>25 分钟</td><td>按时做完并当页对答案</td></tr>
    <tr><td class="m">周五</td><td>回炉本周错题（只做错过的）</td><td>20 分钟</td><td>重做后仍错的标红</td></tr>
    <tr><td class="m">周六</td><td>整套综合卷一次做完（不查答案）</td><td>45–60 分钟</td><td>做完立刻对答案</td></tr>
    <tr><td class="m">周日</td><td>三件事：错题重做＋进复习表＋写下周补哪页</td><td>10 分钟</td><td>写下一页名字</td></tr>
  </table>

  <div class="box" style="margin-top:2.2mm">
    <h3>家长只做三件事（别多做）</h3>
    <ul>
      <li><b>念题不讲解</b>：孩子卡住时，只把题干读一遍或让他自己读第二遍，不替他找思路。</li>
      <li><b>只听不复述</b>：让他讲，讲完问一句「哪里最容易错？」，然后结束。</li>
      <li><b>只查勾不查对错</b>：每天只看三态格有没有勾、错题页有没有记，不批改内容——批改是老师的事。</li>
    </ul>
  </div>
  <div class="foot">安韬蓝宝书 ｜ 学习方法卡 ｜ 第 1 页 ｜ 方法来源：费曼／康奈尔／SQ3R／番茄／思维导图（通识），落地方案为本体系自编</div>
</div>
"""

P2 = """
<div class="page">
  <div class="tag">安韬蓝宝书 · 使用方法卡</div>
  <div class="pgno">第 2 页 / 共 2 页</div>
  <h1>错题本与限时训练 <span class="sub">错题不是收藏品，是要重做的题</span></h1>
  <div class="lead">知乎上关于错题本吵了很多年，吵来吵去结论其实一致：<b>省时间的做法才活得下去，能重做的错题才有用</b>。
    下面这套是「三色＋只用一步＋归因四问」，一张错题页 5 分钟能整理完，才可能坚持一学期。</div>

  <h2>一、三色笔，各管一件事</h2>
  <table>
    <tr><th>颜色</th><th>写什么</th><th>为什么</th></tr>
    <tr><td class="m">黑笔</td><td>抄题干，或直接剪贴／拍照打印贴上去</td><td>省时间；题干不是重点</td></tr>
    <tr><td class="m">蓝笔</td><td><b>只写自己卡住的那一步</b>（不是全解）</td><td>复习时一眼看到"我在哪断的"</td></tr>
    <tr><td class="m">红笔</td><td>错因一句话 ＋ 正确做法一句话</td><td>形成可迁移的规则，下次遇到同类题能想起来</td></tr>
  </table>

  <h2>二、归因四问（红笔那句话从这四问里选一个）</h2>
  <div class="two">
    <div class="box">
      <h3>问自己四个问题</h3>
      <ol>
        <li><b>概念不清？</b>→ 回去看那张卡，重讲一遍</li>
        <li><b>算错／写错？</b>→ 这题不重做，去做 5 道同类计算</li>
        <li><b>看错题？</b>→ 抄题干时把关键词圈出来</li>
        <li><b>没思路？</b>→ 这题抄进"母题本"，找同类的 2 道对照</li>
      </ol>
    </div>
    <div class="box">
      <h3>错题页只要四行</h3>
      <ul>
        <li>题干（剪贴/拍照）</li>
        <li>我卡在哪一步（蓝）</li>
        <li>错因属于四问里的哪个（红）</li>
        <li>什么时候重做（写日期，进间隔复习表）</li>
      </ul>
    </div>
  </div>

  <h2>三、限时训练怎么练（这套册子的题型库就是为此准备的）</h2>
  <table>
    <tr><th>练什么</th><th>怎么练</th><th>判据</th></tr>
    <tr><td class="m">单题型</td><td>一次只做一页题型库，计时 10–15 分钟</td><td>超时 1.5 倍＝不熟，明天再做同页</td></tr>
    <tr><td class="m">整卷感</td><td>综合卷一次做完，中间不查答案</td><td>45–60 分钟；做完立刻对答案</td></tr>
    <tr><td class="m">真题</td><td>每周 1 套，按考试时间</td><td>错题第二天<b>重做</b>，不是看答案</td></tr>
  </table>

  <div class="box" style="margin-top:2.4mm">
    <h3>每周日 10 分钟：三件事做完就收</h3>
    <ul>
      <li>本周错题<b>重做</b>一遍（只做错过的，不看新题）</li>
      <li>把仍然错的，标进间隔复习表的对应节点</li>
      <li>写一句：下周先补哪一页（只写一页，写多了做不到）</li>
    </ul>
  </div>


  <h2>错题记录表（一页记 10 条，够了）</h2>
  <table>
    <tr><th>日期</th><th>册·页·题号</th><th>我卡在哪一步（蓝）</th><th>归因（四问选一）</th><th>重做日期</th><th>重做结果</th></tr>
    {WROWS}
  </table>
  <div class="foot">安韬蓝宝书 ｜ 学习方法卡 ｜ 第 2 页 ｜ 错题三色与归因四问：网络高赞做法归纳，本体系落地改写</div>
</div>
"""

WROW = '<tr><td></td><td></td><td></td><td>□概念 □算错 □看错 □没思路</td><td></td><td>□对 □仍错</td></tr>'
wrows = '\n    '.join(WROW for _ in range(10))

html = ('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>' + CSS +
        '</style></head><body>' + P1 + P2.replace('{WROWS}', wrows) + '</body></html>')

out = sys.argv[1] if len(sys.argv) > 1 else '安韬蓝宝书-学习方法卡.pdf'
HTML(string=html).write_pdf(out)
print('OK', out)
