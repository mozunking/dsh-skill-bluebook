<p align="center">
  <a href="安韬蓝宝书-v4.3-三页介绍.pdf">
    <img src="docs/preview-3pages.png" alt="安韬蓝宝书 · 三页图文介绍" width="860">
  </a>
</p>

<h1 align="center">安韬蓝宝书 · Antao Blue Book</h1>

<p align="center"><b>把教材，变成能自查、能打印、能回炉的复习组织册。</b></p>

<p align="center">
  <img src="https://img.shields.io/badge/version-v4.3-0284c7?style=flat-square" alt="version v4.3">
  <img src="https://img.shields.io/badge/output-A4%20PDF-38bdf8?style=flat-square" alt="A4 PDF">
  <img src="https://img.shields.io/badge/subjects-7-0ea5e9?style=flat-square" alt="7 subjects">
  <img src="https://img.shields.io/badge/verified-14%20books%20%7C%20384%20pages-111827?style=flat-square" alt="verified 14 books and 384 pages">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/license-custom%20non--commercial-64748b?style=flat-square" alt="custom non-commercial license">
  <img src="https://github.com/mozunking/antao-bluebook/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI">
</p>

<p align="center">
  <a href="安韬蓝宝书-v4.3-三页介绍.pdf">三页介绍 PDF</a> ·
  <a href="samples/g7-final-20261216/">14 本终版样册</a> ·
  <a href="https://github.com/mozunking/antao-bluebook/releases">Releases</a> ·
  <a href="#快速开始">快速开始</a> ·
  <a href="#质量闸门">质量闸门</a> ·
  <a href="#仓库结构">仓库结构</a> ·
  <a href="SKILL.md">SKILL.md</a> ·
  <a href="#english">English</a>
</p>

<p align="center">
  <a href="https://github.com/mozunking/antao-bluebook/releases/download/v4.3/antao-bluebook-skill-v4.3-desensitized.zip">
    <img src="https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-v4.3%20%E6%8A%80%E8%83%BD%E5%8C%85-0284c7?style=for-the-badge" alt="下载 v4.3 技能包">
  </a>
  <a href="https://github.com/mozunking/antao-bluebook/releases/download/v4.3/antao-bluebook-g7-final-14books.zip">
    <img src="https://img.shields.io/badge/%E4%B8%8B%E8%BD%BD-14%20%E6%9C%AC%E7%BB%88%E7%89%88%E6%A0%B7%E5%86%8C-111827?style=for-the-badge" alt="下载 14 本终版样册">
  </a>
</p>

<p align="center"><sub>校验：<a href="https://github.com/mozunking/antao-bluebook/releases/download/v4.3/SHA256SUMS">SHA256SUMS</a></sub></p>

---

## 这是什么

安韬蓝宝书是一套给 AI agent 用的**复习组织册生产技能**：输入学段/年级、教材版本和科目（任何有目录的教材），它把目录整理成两本可打印的 A4 册子。

| 册 | 回答的问题 | 一页里有什么 |
|---|---|---|
| **系统知识册** | 这个知识点是什么、怎么用、错在哪？ | 概念定义 → 图解规则 → 典型例题 → 变式 → 易错 → 本卡自测 |
| **题型方法册** | 这类题怎么认、按什么步骤做？ | 题型本质 → 真题例题（红色「分步做」＋口诀）→ 易错 → 照口诀做 → 分层练 |

它不是题库，也不承诺分数。它负责**不漏、能查、能回炉**：把「该会的」整理成能自查的卡，把「常考的」整理成能照抄的模板。

- **适用范围**：任何一本有目录的教材——小学、初中、高中、大学、职业培训、语言学习都可；用于单元复习、期中期末、假期预习、亲子/自学辅导。
- **已验证学科**：语文、数学、英语、历史、地理、生物、道德与法治；其他学科按 `SKILL.md` 的通用流程适配。
- **已实做验证**：七上 7 科 14 本、384 页；每本为独立 PDF，全部偶数页。
- **打印默认**：A4、100%、双面长边翻页；每册偶数页。

## 核心特性

- **两本一套，分工明确**：系统知识册负责「先懂」，题型方法册负责「会做」；不是把知识摘抄和题目混装在一起。
- **一页一个闭环（v4.3）**：概念定义独立第一卡；例题只保留完整题干＋红色「分步做」；变式、易错、本卡自测各自成卡。
- **自评三态**：每张可学卡右上角印 `□会 □模糊 □不会`；学完当场勾，考前只翻「模糊 / 不会」。
- **不是模板灌装**：一页一页设计、一张图一张图绘制；页卡、渲染图与 `pageplan_check` 是可查证据。
- **学科特异性**：英语 70 篇短文（每篇约 100—130 词，覆盖 1600 核心词，可 3 篇/页）；语文 24 课 × 7 卡、8 类题型；数学覆盖到内核层与固定步骤；史地生道有独立骨架。
- **工程化交付**：Python 构建器、构建期表格列数断言、五道版面闸门、偶数页双面检查，结果可以重放。
- **真实页验证**：14 本 384 页终版经 `xaudit` 14/14 本 0 问题、`overlap` 0 压字、`duplex_check` 14/14 偶数页、构建期表格校验通过。

## v4.3 更新

- 知识卡拆卡：概念定义首卡，例题、变式、易错、本卡自测分卡。
- 构建期表格列数断言：行数错位直接失败；对照表自动补「项目」列；新增 `scripts/validate_tables.py`。
- 英语：70 篇短文支持每页 3 篇；方法卡与分层练优先近年期末真题，标区/学年/题号；听力无公开原文时单列边界。
- 语文：24 课每课 7 卡；8 类题型均含考核点、方法卡、变式、答题模板、自测。
- 低填充页先用「本卡自测／错因回炉」等可检验动作补，再重排；`fill_exempt` 只给结构性留白。
- 历史/道法沿用旧版式时在交付说明中明确标注「内容完整、版式未统一」。

完整变更历史见 [CHANGELOG.md](CHANGELOG.md)。

## 先看样例

| 文件 | 说明 |
|---|---|
| [安韬蓝宝书-v4.3-三页介绍.pdf](<安韬蓝宝书-v4.3-三页介绍.pdf>) | 3 页 A4 图文：是什么、一页拆开、怎么用 |
| [七上 14 本终版样册（384 页）](samples/g7-final-20261216/) | 7 科 × 2 册；含打印清单、页数与验证说明 |
| [七上数学北京版-全覆盖题型库](<examples/七上数学北京版全覆盖题型库（安韬蓝宝书）.pdf>) | 题型方法册样例 |
| [七上道法统编版-全覆盖知识册](<examples/七上道法统编版全覆盖知识册（安韬蓝宝书）.pdf>) | 系统知识册样例 |
| [三上数学北师大版-全覆盖知识册](<examples/三上数学北师大版全覆盖知识册（安韬蓝宝书）.pdf>) | 小学数学样例 |
| [学习方法卡](<examples/安韬蓝宝书-学习方法卡.pdf>) | 费曼 / 康奈尔 / SQ3R / 番茄 / 思维导图 |
| [间隔复习表](<examples/安韬蓝宝书-间隔复习表.pdf>) | 1·2·4·7·15·30·60 天复习节奏 |
| [课标覆盖对照表](<examples/安韬蓝宝书-课标覆盖对照表.pdf>) | 教材 / 课标 / 知识卡对照 |

## 快速开始

### 让 AI agent 使用

1. Clone 本仓库，或把整个文件夹交给你的编码智能体。
2. 让智能体读取 [`SKILL.md`](SKILL.md)。
3. 给它一条明确指令：

```text
按 SKILL.md 的规范，给七上（2024 秋北京版）做一套安韬蓝宝书：
科目：数学
输出：系统知识册 + 题型方法册
用途：期末复习
```

它会按 `SKILL.md` 的四步执行：**认人 → 核教材目录 → 定册型 → 逐页设计 → 过闸门**。

> 教材版本是第一步，不能跳过。同一个「七年级数学」，人教版、北师大版、北京版的单元完全不同；版本错了，整本作废。

### 本地检查

```bash
git clone https://github.com/mozunking/antao-bluebook.git
cd antao-bluebook

bash install.sh
python3 -m py_compile scripts/*.py data/*.py
python3 scripts/validate_tables.py --selftest

# 立即看到一张配套工具页
python3 scripts/build_review_sheet.py 间隔复习表.pdf
```

依赖：Python 3.10+、WeasyPrint、Pillow，以及 poppler（`pdfinfo` / `pdftoppm` / `pdftotext`；没有 poppler 时会回退 PyMuPDF）。

`data/` 里的样例是数据结构与版式模板；正式生成自己的书时，请按教材目录逐节核对并重建页卡。完整出书命令见 [`SKILL.md`](SKILL.md) 第 4 节。

## 仓库结构

```text
antao-bluebook/
├── SKILL.md                        完整执行规范（给智能体读）
├── 安韬蓝宝书-v4.3-三页介绍.pdf     三页图文介绍
├── references/                     学科、版式、验收与踩坑清单
├── scripts/                        构建器、五道闸门、表格断言、工具页
├── data/                           样例数据模块与空模板
├── examples/                       6 本轻量样例 PDF
├── samples/                        14 本七上终版样册（384 页）
├── docs/                           README 用预览图与 social preview
├── .github/workflows/ci.yml        CI：编译、表格自测、PDF 冒烟、偶数页检查
├── install.sh                      一键装环境
├── 出书.sh                         按数据模块生成 PDF
├── 版权与授权声明.md               使用范围
├── LICENSE                         授权摘要
├── CHANGELOG.md
└── CONTRIBUTING.md
```

关键文件：

- [`SKILL.md`](SKILL.md)：先读这份；它定义内容规范、版式、验收标准与四步流程。
- [`references/蓝宝书验收标准-v4.3.md`](references/蓝宝书验收标准-v4.3.md)：六项硬标准、内容底线、十道硬闸门。
- [`references/逐页设计法.md`](references/逐页设计法.md)：页卡、图卡、一页五步。
- [`references/踩坑清单.md`](references/踩坑清单.md)：真实项目里踩过的坑与修法。
- [`references/系统性编写规范.md`](references/系统性编写规范.md)：证据、页型与学科打法。

## 质量闸门

| 闸门 | 检查内容 |
|---|---|
| `scripts/check_pages.py` | 页数、页码、填充率、页脚压线 |
| `scripts/overlap.py` | 词框互相重叠 > 30% 判红 |
| `scripts/xaudit.py` | 串科词、页码错位、页指针越界、承诺未兑现、品牌漏页 |
| `scripts/pageplan_check.py` | 页卡、块重复、图唯一、怎么看、渲染图 |
| `scripts/visual_audit.py` | 图解、封面、定位表、去重、旧称 |
| `scripts/validate_tables.py` | HTML 表格每行单元格数一致（构建期断言） |
| `scripts/duplex_check.py` | 每份 PDF 必须为偶数页 |

```bash
python3 scripts/check_pages.py <pdf>
python3 scripts/xaudit.py .
python3 scripts/overlap.py .
python3 scripts/pageplan_check.py pageplan.json --pdf <pdf>
python3 scripts/visual_audit.py <pdf>
python3 scripts/validate_tables.py <html>
python3 scripts/duplex_check.py <pdf>
```

任何一项不达标，回去改数据或重排，不要调低阈值。

每次 push / PR 自动运行 [`.github/workflows/ci.yml`](.github/workflows/ci.yml)：编译检查、表格断言自测、工具页 PDF 冒烟，以及 14 本终版样册的偶数页、品牌/串科与压字检查。

## 打印

**A4 · 100% · 双面长边翻页**。每册页数必须为偶数；样例与正式册都一样。

```bash
python3 scripts/rasterize_300dpi.py "samples/g7-final-20261216/七上数学北京版-系统知识册（安韬蓝宝书）.pdf"
lp -o media=A4 -o sides=two-sided-long-edge "samples/g7-final-20261216/七上数学北京版-系统知识册（安韬蓝宝书）-打印版.pdf"
```

先栅格化的原因见 [`references/踩坑清单.md`](references/踩坑清单.md) 第 1 条：某些打印机会把未栅格化 PDF 里的英文和数字整片丢掉。

## 文档

- [`SKILL.md`](SKILL.md) — 完整执行规范
- [`references/蓝宝书验收标准-v4.3.md`](references/蓝宝书验收标准-v4.3.md) — 验收总清单
- [`references/教材版本核对.md`](references/教材版本核对.md) — 教材版本怎么核
- [`references/资料源与真题渠道.md`](references/资料源与真题渠道.md) — 真题和资料从哪里找
- [`版权与授权声明.md`](版权与授权声明.md) — 使用范围
- [`安韬蓝宝书-v4.3-三页介绍.pdf`](<安韬蓝宝书-v4.3-三页介绍.pdf>) — 三页快速了解

## 已知边界

- 14 本验证基于七上 7 科、2024 秋教材版本；其他学段、年级和地区的教材需要按 `SKILL.md` 重新核对目录。
- 英语 T01 使用 2024—2025 海淀期末听力原文与题干，不是原考录音；其他没有公开音频/原文的听力题仍只保留听前预测示例，不冒充真题原文。
- 历史/道法方法册已按新模板重排；其中的分层练仍为 2024 题库巩固。未出 300dpi 栅格打印版，当前样册为 A4 矢量 PDF。
- 本仓库提供学习方法和排版工具，不保证任何分数提升。

## English

**Antao Blue Book** is an AI-agent skill that turns any textbook outline (any subject or level, not only K-12) into printable A4 review workbooks. Each subject gets two books: a **System Knowledge Book** (concept cards, diagrams, worked examples, variants, common mistakes, self-tests) and a **Method Book** (question-type essence, real exam examples, step-by-step solutions, mnemonics, error analysis, drills).

The repository includes the full skill instructions, reference standards, Python builders, validation scripts, six quick sample PDFs, the complete 14-book final set (384 pages), and a three-page visual introduction.

Search keywords: AI study guide, printable review book, study notes generator, knowledge cards, question-type method book, any textbook, Chinese K-12, higher education, self-study, vocational training, exam preparation, AI agent skill, educational PDF.

中文检索词：安韬蓝宝书、复习组织册、系统知识册、题型方法册、知识卡、可打印学习资料、AI 技能。

## 许可

允许：

- 给自己孩子使用、打印、复印；
- 改内容、改题目、调版式；
- 原样二次分发本技能包，保留完整包与授权声明。

不允许（须书面授权）：

- 改名冒充、去掉作者与版本信息；
- 售卖册子或技能包，放进付费课程/社群/网盘获利；
- 把本包的方法论、规范文本、构建器改写后当作自己的原创成果发布。

授权全文见 [`版权与授权声明.md`](版权与授权声明.md)；英文摘要见 [`LICENSE`](LICENSE)。本包是学习方法和排版工具，不保证分数提升；教材以所用版本为准，标「待核」的内容请自行核对课本。

## Contributing

欢迎提 Issue 和 PR，尤其是新的年级/学科/教材版本样例、排版问题与可重放测试。提交前请读 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

不要提交学生个人信息、未获授权的教材原文、商业教辅题目或图片。

---

<p align="center">
  如果这个项目对你有帮助，欢迎 Star；也欢迎在 Issues 里提名你需要的年级、学科和教材版本。
</p>

---

## 作为 DSH 插件安装（智能体技能市场）

同一个仓库既是内容仓，也是 DSH 插件包根：装好后智能体清单里会多出技能 `antao-bluebook`（中文名「安韬蓝宝书」）。

1. 打开 DeepSeek Harness →「插件」→「发现」→ 添加插件源，填 `https://github.com/mozunking/dsh-skill-bluebook`。
2. 安装 `dsh-skill-bluebook`，启用后在技能清单里应能看到 `antao-bluebook`。
3. 直接说「给初二数学人教版出一本复习册」，或用 `/antao-bluebook` 显式调用。

命令行装法（同一条 spec，`#` 后是发布 commit）：

```
git+https://github.com/mozunking/dsh-skill-bluebook.git#<40位commit>
```

插件运行期只读包内 `SKILL.md`；不联网、不写包外文件。出 PDF 仍需本机 Python 3.10+ / WeasyPrint / poppler（见 `install.sh`）。详细说明见 `docs/DETAIL.md`，许可见 `LICENSE`。
