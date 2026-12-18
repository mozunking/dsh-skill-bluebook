# -*- coding: utf-8 -*-
"""安韬蓝宝书 · 数据模块空模板
复制本文件，改名成「我家孩子-七上数学.py」，按下面填内容即可。
字段全部可省略；省略＝该块不渲染。
完整字段说明见 references/数据模型.md
"""

BOOK = {
    'label': '安韬蓝宝书 · 七上数学 · 北京版',   # 左上角总标签
    'short': '七上数学',                     # 页脚短名
    'title': '七上数学 知识地图',            # 封面主标题
    'sub': '期末 70% ＋ 中考 30%',           # 封面副标题
    'foot': '安韬蓝宝书 ｜ 2026 秋',             # 每页页脚
    'vernote': '教材目录已核：教参（2025 秋）',
    'how': '用法：先看必会清单，再做自测，错的翻回对应知识点。',
    'toc': '本册结构',
    'tablename': '单元与页数',
    'table': [
        ['第一单元', '有理数', '第 2–3 页'],
    ],
    'tablew': ['18%', '52%', '30%'],
    'planname': '考前 7 天怎么用',
    'plan': [
        ['D1–D2', '过 1–2 单元的必会清单，做完自测'],
        ['D3–D4', '过 3–4 单元'],
        ['D5', '错题本重做，只做错过的'],
        ['D6', '整册自测，限时'],
        ['D7', '只看易错陷阱和必背卡片'],
    ],
    'judge': [
        ('0 既不是正数也不是负数。', '✓', ''),
    ],
    'last3': ['D-3：把全部必会清单默一遍。', 'D-1：只看易错陷阱。'],
}

UNITS = [
    {
        'no': '一',
        'name': '有理数',
        'sub': '正负数 · 数轴 · 相反数 · 绝对值 · 运算',
        'points': [
            '正数 > 0，负数 < 0，**0 既不是正数也不是负数**。',
            '数轴上**右边的数总比左边的大**。',
        ],
        'sight': [
            '求绝对值：先判正负，再脱绝对值符号。',
        ],
        'errors': [
            '✗ |−3| = −3 → ✓ |−3| = 3（绝对值永远 ≥ 0）',
        ],
        'selftest': [
            '计算 |−5| − |3| = ?',
        ],
        'cards': [
            ('绝对值', '到原点的距离，永远 ≥ 0'),
        ],
        'fills': ['本节我先错在哪：'],
        # 复杂概念图解：内联 SVG，图上标中文，fignote 写「怎么看」
        'fig': '''<svg viewBox="0 0 520 96" xmlns="http://www.w3.org/2000/svg">
  <line x1="20" y1="52" x2="500" y2="52" stroke="#16233a" stroke-width="1.4"/>
  <polygon points="500,52 490,47 490,57" fill="#16233a"/>
  <g font-size="11" fill="#4a5c78" text-anchor="middle" font-family="sans-serif">
    <line x1="70" y1="46" x2="70" y2="58" stroke="#16233a"/><text x="70" y="74">−5</text>
    <line x1="130" y1="46" x2="130" y2="58" stroke="#16233a"/><text x="130" y="74">−3</text>
    <line x1="260" y1="42" x2="260" y2="62" stroke="#16233a" stroke-width="1.6"/><text x="260" y="78">0</text>
    <line x1="390" y1="46" x2="390" y2="58" stroke="#16233a"/><text x="390" y="74">3</text>
    <line x1="450" y1="46" x2="450" y2="58" stroke="#16233a"/><text x="450" y="74">5</text>
  </g>
  <g stroke="#e2574c" stroke-width="1.6">
    <line x1="130" y1="30" x2="260" y2="30"/><line x1="130" y1="26" x2="130" y2="34"/>
    <line x1="260" y1="26" x2="260" y2="34"/>
    <line x1="260" y1="30" x2="390" y2="30"/><line x1="390" y1="26" x2="390" y2="34"/>
  </g>
  <text x="195" y="22" font-size="11" fill="#e2574c" text-anchor="middle" font-family="sans-serif">|−3|＝3</text>
  <text x="325" y="22" font-size="11" fill="#e2574c" text-anchor="middle" font-family="sans-serif">|3|＝3</text>
  <text x="250" y="94" font-size="10.5" fill="#7b8ca6" text-anchor="middle" font-family="sans-serif">箭头＝到原点的距离，不表示方向</text>
</svg>''',
        'fignote': '怎么看：先在数轴上找到这个数，再数它到 0 有几格——格数就是绝对值，与在 0 左边还是右边无关。',
    },
]

EXTRAS = [
    {
        'title': '附录 A · 公式与法则速查',
        'uh': '附录 A',
        'rows': [
            ['有理数加法', '同号相加取同号，绝对值相加；异号相加取绝对值大的符号'],
            ['减法', 'a − b = a + (−b)'],
        ],
        'widths': ['26%', '74%'],
    },
]
