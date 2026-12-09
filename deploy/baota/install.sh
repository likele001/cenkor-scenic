#!/bin/bash
set -e

APP_DIR="/www/wwwroot/cenkor-scenic"
BACKEND_DIR="$APP_DIR/backend"
VENV_DIR="$BACKEND_DIR/venv"

echo "=== cenkor-scenic 宝塔面板部署脚本 ==="

echo "[1/6] 创建 Python 虚拟环境..."
python3 -m venv "$VENV_DIR"

echo "[2/6] 安装 Python 依赖..."
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install -r "$BACKEND_DIR/requirements.txt"

echo "[3/6] 创建数据目录..."
mkdir -p /www/wwwroot/cenkor-scenic/uploads /www/wwwroot/cenkor-scenic/logs

echo "[4/6] 执行数据库迁移..."
cd "$BACKEND_DIR"
"$VENV_DIR/bin/alembic" upgrade head

echo "[5/6] 创建启动脚本..."
cat > "$BACKEND_DIR/run.sh" << 'RUNEOF'
#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
exec uvicorn app.main:app --host 0.0.0.0 --port 8900 --workers 2
RUNEOF
chmod +x "$BACKEND_DIR/run.sh"

echo "[6/6] 配置完成 ==="
echo ""
echo "========================================="
echo "  宝塔面板配置步骤："
echo "========================================="
echo ""
echo "1. 宝塔面板 → Python项目管理器 → 添加项目"
echo "   - 项目路径: $BACKEND_DIR"
echo "   - 启动方式: uvicorn"
echo "   - 启动命令: app.main:app"
echo "   - 端口: 8900"
echo "   - Python版本: 3.11"
echo "   - 虚拟环境: $VENV_DIR"
echo ""
echo "2. 宝塔面板 → 网站 → 添加站点"
echo "   - 域名: your-domain.com"
echo "   - 反向代理目标: http://127.0.0.1:8000"
echo ""
echo "3. 宝塔面板 → 数据库 → 创建数据库"
echo "   - 数据库名: scenic"
echo "   - 用户: scenic"
echo "   - 密码: li2345678"
echo ""
echo "4. 执行数据库迁移:"
echo "   cd $BACKEND_DIR"
echo "   source venv/bin/activate"
echo "   alembic upgrade head"
echo ""
echo "5. 健康检查: http://your-domain.com/api/v1/healthz"
echo "========================================="
