#!/bin/bash
set -e

APP_DIR="/opt/cenkor-scenic"
BACKEND_DIR="$APP_DIR/backend"
FRONTEND_DIST="/opt/cenkor-scenic/frontend/dist"

echo "=== cenkor-scenic 升级脚本 ==="

echo "[1/5] 备份..."
bash "$APP_DIR/scripts/backup.sh"

echo "[2/5] 升级代码..."
# (由发布流程替换代码，此处为骨架)

echo "[3/5] 数据库迁移..."
cd "$BACKEND_DIR"
alembic upgrade head

echo "[4/5] 替换前端产物..."
# (由发布流程替换 dist，此处为骨架)

echo "[5/5] 健康检查..."
sleep 2
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8900/healthz)
if [ "$HTTP_CODE" != "200" ]; then
    echo "[ERROR] 健康检查失败 (HTTP $HTTP_CODE)，请手动回滚"
    echo "备份位置: /www/wwwroot/cenkor-scenic/backups/"
    exit 1
fi

echo "=== 升级完成 ==="
