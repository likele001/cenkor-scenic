# cenkor-scenic 辰科景区安全巡检与台账系统

面向中小景区（3A及以下、乡村景区、生态园、研学基地）的安全巡检隐患闭环系统。
支持私有部署，数据完全自主可控，不依赖任何第三方 SaaS。

## 开源版包含

点位管理 / 扫码巡检 / 隐患上报 / 工单派单闭环 / 设备维保 / 台账导出 / 小程序打卡

## 商业扩展（另购）

研学团队报备 · AI 智能辅助 · 增强看板 · 值班值守 · 保洁工单 · 报表模板设计器

## 技术栈

- 后端：Python 3.11 + FastAPI + SQLAlchemy 2.0 + Alembic + Pydantic v2
- 前端：React 18 + TypeScript + Vite + Ant Design 5
- 小程序：微信原生
- 数据库：MySQL 8.0
- 缓存：Redis（可选，降级可用）
- 部署：Docker Compose / 宝塔一键脚本

## 本地开发

### 后端

```bash
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

### 前端

```bash
cd frontend
npm install
npm run dev
```

### 小程序

用微信开发者工具打开 `miniprogram/` 目录。

## 部署

- Docker Compose：`deploy/docker/docker-compose.yml`
- 宝塔脚本：`deploy/baota/install.sh`
- 协议：AGPL-3.0

## 支持

托管部署 / 私有化实施 / 年度维保
