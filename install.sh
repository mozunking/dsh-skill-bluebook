#!/usr/bin/env bash
# 安韬蓝宝书 · 一键装环境（Ubuntu/Debian 与 macOS 都尽力兼容）
set -e

echo "==> 检查 python3"
command -v python3 >/dev/null || { echo "缺 python3，先装 python3"; exit 1; }

echo "==> 装 WeasyPrint + Pillow（走清华镜像，国内快）"
python3 -m pip install -q --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple || true
python3 -m pip install -q weasyprint pillow -i https://pypi.tuna.tsinghua.edu.cn/simple

echo "==> 检查 poppler（pdfinfo / pdftoppm / pdftotext）"
if command -v pdftoppm >/dev/null && command -v pdfinfo >/dev/null && command -v pdftotext >/dev/null; then
  echo "    poppler 已就绪"
else
  echo "    缺 poppler-utils，尝试安装："
  if command -v apt-get >/dev/null; then
    sudo apt-get update -qq && sudo apt-get install -y poppler-utils
  elif command -v brew >/dev/null; then
    brew install poppler
  else
    echo "    请手动安装 poppler-utils 后重跑"; exit 1
  fi
fi

echo "==> 自检"
python3 - <<'PY'
import weasyprint, PIL
print('   weasyprint', weasyprint.__version__)
print('   pillow', PIL.__version__)
PY
echo "==> 完成。下一步：bash 出书.sh data/样例-三上数学.py 试出.pdf"
