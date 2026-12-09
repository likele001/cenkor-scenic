#!/bin/bash
set -e

APP_DIR="/opt/cenkor-scenic"
BACKEND_DIR="$APP_DIR/backend"
BACKUP_DIR="/www/wwwroot/cenkor-scenic/backups"
UPLOADS_DIR="/www/wwwroot/cenkor-scenic/uploads"
RETENTION_DAYS=30

mkdir -p "$BACKUP_DIR"

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/cenkor-scenic_$TIMESTAMP"

echo "=== cenkor-scenic 备份 ==="

echo "[1/2] 备份数据库..."
mysql -u scenic -pli2345678 scenic -e "SELECT 1" 2>/dev/null || { echo "[ERROR] 数据库连接失败"; exit 1; }
mysqldump -u scenic -pli2345678 scenic > "${BACKUP_FILE}.sql"

echo "[2/2] 打包附件..."
tar czf "${BACKUP_FILE}_uploads.tar.gz" -C "$UPLOADS_DIR" . 2>/dev/null || true

echo "=== 备份完成: ${BACKUP_FILE} ==="

echo "清理 ${RETENTION_DAYS} 天前的备份..."
find "$BACKUP_DIR" -name "cenkor-scenic_*" -mtime +${RETENTION_DAYS} -delete
