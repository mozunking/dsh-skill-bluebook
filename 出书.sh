#!/usr/bin/env bash
# 安韬蓝宝书 · 一条命令出 PDF
# 用法：bash 出书.sh <数据模块.py> <输出.pdf>
#   例：bash 出书.sh data/样例-三上数学.py 安韬蓝宝书-三上数学-知识册.pdf
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"

if [ $# -lt 2 ]; then
  echo "用法：bash 出书.sh <数据模块.py> <输出.pdf>"
  echo "例：  bash 出书.sh data/样例-三上数学.py out.pdf"
  exit 1
fi

DATA="$1"
OUT="$2"

[ -f "$DATA" ] || { echo "找不到数据文件：$DATA"; exit 1; }

# build_unitbook.py 接受「模块名或路径」两种写法：这里统一转成不带 .py 的绝对路径
MOD="${DATA%.py}"

echo "==> 出 PDF：$MOD -> $OUT"
python3 "$HERE/scripts/build_unitbook.py" "$MOD" "$OUT"

echo "==> 过闸门"
python3 "$HERE/scripts/check_pages.py" "$OUT" || {
  echo
  echo "!! 闸门未过。看上面 low 列表里的页码，回去补内容再出。"
  echo "!! 逐页明细：python3 scripts/measure_fill.py $OUT"
  exit 1
}
echo "==> 完成：$OUT"
