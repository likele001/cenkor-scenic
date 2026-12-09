#!/bin/bash
echo "=== cenkor-scenic 代码检查 ==="
cd "$(dirname "$0")/../backend"
python -m py_compile app/main.py && echo "[OK] main.py" || echo "[FAIL] main.py"
echo "=== 检查完成 ==="
