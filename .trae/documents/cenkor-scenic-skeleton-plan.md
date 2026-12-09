# cenkor-scenic 骨架初始化实施计划

> 依据：《cenkor-scenic-开发方案.md》附录 A + 第三/六/七章
> 目标：完成 S0 立项 + S1 主干骨架（第一步），输出可运行的项目骨架
> 状态：待确认

---

## 一、Summary

从零创建 `cenkor-scenic` 独立项目，实现主干骨架（S0+S1 第一步），包括：

- 目录结构初始化（backend / frontend / miniprogram / extensions / deploy / docs / scripts）
- 后端：FastAPI 应用骨架、配置加载（.env + config.yaml）、统一响应体、全局异常、日志分层、JWT 鉴权、RBAC 模型、Alembic 初始化、健康检查 `/healthz`
- 前端：React 18 + Vite 骨架（仅路由框架 + AntD 布局占位）
- 小程序：微信原生骨架（仅 app.js / app.json 占位）
- 插件机制：扫描 `extensions/` 目录、manifest 读取骨架（不做 license 校验，留接口）
- 部署：Docker Compose 骨架 + 宝塔脚本骨架 + Nginx 配置模板
- 文档：README 骨架

**不做**：任何业务模块（用户 CRUD、点位、巡检、工单等），这些是后续步骤。

---

## 二、Current State Analysis

- 项目目录 `/www/wwwroot/cenkor-scenic/` 仅存在两份设计文档：
  - `cenkor-scenic-开发方案.md`（主方案，含技术选型、目录结构、数据模型、接口规范、插件机制、开发 Prompt）
  - `cenkor-scenic-AI赋能专项设计.md`（AI 专项设计，与本次骨架无关）
- 无任何代码、无 git 仓库、无依赖文件
- 需要完全从零搭建

---

## 三、Proposed Changes

### 3.1 目录结构（按方案 3.3 节）

```
cenkor-scenic/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI 入口
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py         # 路由聚合
│   │   │       └── health.py         # /healthz 健康检查
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py             # .env + config.yaml 加载
│   │   │   ├── security.py           # JWT 生成/校验
│   │   │   ├── logging.py            # 日志分层（app/error/audit）
│   │   │   ├── exceptions.py         # 全局异常处理
│   │   │   └── response.py           # 统一响应体
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── base.py               # SQLAlchemy Base + 通用 Mixin
│   │   │   ├── user.py               # sys_user
│   │   │   ├── role.py               # sys_role
│   │   │   ├── permission.py         # sys_permission
│   │   │   ├── user_role.py          # sys_user_role
│   │   │   ├── role_permission.py    # sys_role_permission
│   │   │   ├── operation_log.py      # sys_operation_log
│   │   │   ├── config.py             # sys_config
│   │   │   ├── notification.py       # sys_notification
│   │   │   ├── org_unit.py           # org_unit
│   │   │   ├── point_category.py    # point_category
│   │   │   ├── point.py             # point
│   │   │   ├── inspection.py         # inspection + inspection_photo
│   │   │   ├── hazard.py            # hazard
│   │   │   ├── work_order.py        # work_order + work_order_log + work_order_repair
│   │   │   ├── device.py            # device + device_plan + device_record
│   │   │   ├── file_object.py       # file_object
│   │   │   ├── export_task.py       # export_task
│   │   │   ├── ext_entity_meta.py   # ext_entity_meta
│   │   │   └── ext_license.py       # ext_license
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── common.py            # 通用 Pydantic schema（分页、响应）
│   │   ├── services/
│   │   │   └── __init__.py
│   │   ├── plugins/
│   │   │   ├── __init__.py
│   │   │   ├── loader.py            # 扩展包扫描与加载
│   │   │   ├── manifest.py          # manifest.json 解析
│   │   │   └── hooks.py             # 钩子注册中心
│   │   └── tasks/
│   │       └── __init__.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 0001_initial.py      # 初始迁移（建全部主干表）
│   ├── alembic.ini
│   ├── requirements.txt
│   └── tests/
│       ├── __init__.py
│       └── test_health.py
├── frontend/
│   ├── src/
│   │   ├── main.tsx
│   │   ├── App.tsx
│   │   ├── router/
│   │   │   └── index.tsx
│   │   ├── layouts/
│   │   │   └── AdminLayout.tsx     # AntD ProLayout 占位
│   │   ├── pages/
│   │   │   └── Placeholder.tsx
│   │   ├── api/
│   │   │   └── client.ts           # axios/fetch 封装
│   │   └── stores/
│   │       └── auth.ts             # Zustand auth store
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── vite.config.ts
│   └── .env.example
├── miniprogram/
│   ├── app.js
│   ├── app.json
│   ├── app.wxss
│   ├── project.config.json
│   └── sitemap.json
├── extensions/
│   └── .gitkeep
├── deploy/
│   ├── docker/
│   │   ├── docker-compose.yml
│   │   ├── Dockerfile.backend
│   │   └── Dockerfile.frontend
│   ├── baota/
│   │   └── install.sh              # 宝塔一键脚本骨架
│   ├── debian/
│   │   └── cenkor-scenic.control   # deb 包控制文件骨架
│   └── nginx/
│       └── cenkor-scenic.conf      # Nginx 配置模板
├── docs/
│   ├── README.md
│   └── .gitkeep
├── scripts/
│   ├── backup.sh
│   ├── upgrade.sh
│   └── lint.sh
├── .env.example
├── config.yaml.example
├── .gitignore
└── README.md
```

### 3.2 后端核心文件实现内容

#### `backend/app/main.py`
- 创建 FastAPI 应用实例
- 注册全局异常处理器
- 注册 CORS 中间件
- 注册 `/api/v1` 路由前缀
- 注册 `/healthz` 健康检查
- 启动时调用插件扫描 `extensions/` 目录
- 配置日志初始化

#### `backend/app/core/config.py`
- 使用 `pydantic-settings` 加载 `.env`
- 加载 `config.yaml`（使用 `pyyaml`）
- 暴露 `Settings` 单例：`DATABASE_URL`, `REDIS_URL`, `JWT_SECRET`, `JWT_ALGORITHM`, `JWT_EXPIRE_MINUTES`, `STORAGE_TYPE`, `STORAGE_LOCAL_PATH`, `STORAGE_S3_ENDPOINT`, `APP_VERSION`, `LOG_DIR`, 等
- `config.yaml` 覆盖 `.env` 中同名项

#### `backend/app/core/security.py`
- `create_access_token(data: dict) -> str`：JWT 签发
- `decode_access_token(token: str) -> dict`：JWT 校验
- `hash_password(password: str) -> str`：bcrypt
- `verify_password(plain: str, hashed: str) -> bool`

#### `backend/app/core/exceptions.py`
- 自定义异常类：`AppException`, `NotFoundException`, `ForbiddenException`, `ValidationException`
- 全局异常处理器注册到 FastAPI，返回统一响应体

#### `backend/app/core/response.py`
- `success_response(data, msg="ok")` → `{"code": 0, "msg": "ok", "data": data, "trace_id": ...}`
- `error_response(code, msg)` → `{"code": code, "msg": msg, "data": null, "trace_id": ...}`

#### `backend/app/core/logging.py`
- 三个 logger：`app_logger`, `error_logger`, `audit_logger`
- 按天轮转（`TimedRotatingFileHandler`）
- 日志目录：`logs/app.log`, `logs/error.log`, `logs/audit.log`

#### `backend/app/models/base.py`
- `Base = declarative_base()`
- `TimestampMixin`：`id`, `created_at`, `updated_at`, `created_by`, `deleted_at`
- 所有模型继承 `TimestampMixin`

#### `backend/app/models/*.py`
- 按第六章数据模型清单，实现全部 SQLAlchemy 模型类
- 每个模型文件对应一张表，字段与方案一致
- `inspection_photo` 作为 `inspection` 的关联表单独文件
- `work_order_log`, `work_order_repair` 单独文件

#### `backend/app/plugins/loader.py`
- `scan_extensions(extensions_dir)` → 读取每个子目录的 `manifest.json`
- 返回扩展列表：`[{id, name, version, backend_entry, frontend_asset, hooks, permissions, menus}]`
- 校验 `manifest.json` 格式合法性
- 失败时记录日志但不抛异常（静默跳过）

#### `backend/app/plugins/hooks.py`
- `HookRegistry` 类：注册/触发钩子
- `register_hook(hook_name, callback)`
- `trigger_hook(hook_name, payload)` → 收集所有回调返回值
- 内置钩子常量：`INSPECTION_AFTER_SUBMIT`, `HAZARD_AFTER_CREATE`, `WORKORDER_AFTER_CLOSE`, `REPORT_BEFORE_EXPORT`, `DASHBOARD_WIDGETS`, `NAV_MENUS`, `AUTH_USER_PROVIDERS`

#### `backend/app/api/v1/health.py`
- `GET /healthz`
- 检查：数据库连接（SELECT 1）、Redis 连接（可选，不可用则跳过）、存储可写（写临时文件）、当前版本号、扩展包加载状态
- 返回统一响应体

#### `backend/alembic/versions/0001_initial.py`
- 创建全部主干表（按第六章清单）
- 包含索引创建

### 3.3 前端核心文件

#### `frontend/src/main.tsx`
- React 18 入口，挂载 App

#### `frontend/src/App.tsx`
- 路由配置（React Router v6）
- 登录页 → 后台布局 → 占位页

#### `frontend/src/layouts/AdminLayout.tsx`
- AntD `Layout` + `Sider` + `Header` + `Content`
- 左侧菜单（占位，后续由权限点驱动）
- 顶部用户信息 + 退出

#### `frontend/src/api/client.ts`
- fetch/axios 封装，自动带 JWT
- 统一错误处理（401 跳登录）

#### `frontend/package.json`
- 依赖：`react`, `react-dom`, `react-router-dom`, `antd`, `@ant-design/icons`, `zustand`, `@tanstack/react-query`, `axios`, `typescript`, `vite`

### 3.4 小程序骨架

#### `miniprogram/app.js`
- `onLaunch`：检查登录态
- 全局 `globalData`

#### `miniprogram/app.json`
- 页面注册（仅 `pages/index/index` 占位）
- `tabBar` 占位

### 3.5 部署骨架

#### `deploy/docker/docker-compose.yml`
- 服务：`backend`（FastAPI）, `frontend`（Nginx 静态）, `mysql`, `redis`
- 卷映射：数据持久化

#### `deploy/nginx/cenkor-scenic.conf`
- 反向代理 `/api` → backend
- 静态文件 `/` → frontend dist

#### `scripts/upgrade.sh`
- 骨架：备份 → alembic upgrade → 前端产物替换 → 健康检查 → 失败回滚提示

#### `scripts/backup.sh`
- 骨架：mysqldump + 附件打包 + 轮转保留

### 3.6 配置文件

#### `.env.example`
```
APP_NAME=cenkor-scenic
APP_VERSION=0.1.0
DEBUG=true
DATABASE_URL=mysql+pymysql://scenic:li2345678@localhost:3306/scenic
REDIS_URL=redis://localhost:6379/0
JWT_SECRET=change-me-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=1440
STORAGE_TYPE=local
STORAGE_LOCAL_PATH=/data/cenkor-scenic/uploads
LOG_DIR=/data/cenkor-scenic/logs
```

#### `config.yaml.example`
```yaml
server:
  host: 0.0.0.0
  port: 8000
inspection:
  gps_enabled: true
  gps_radius_meters: 200
  photo_required: false
workorder:
  default_deadline_hours: 48
storage:
  type: local
  local_path: /data/cenkor-scenic/uploads
backup:
  retention_days: 30
```

---

## 四、Assumptions & Decisions

1. **数据库**：使用 MySQL 8.0，SQLAlchemy 2.0 风格（`Mapped` + `mapped_column`）
2. **JWT**：使用 `python-jose` 或 `PyJWT`，HS256 算法
3. **密码**：使用 `passlib[bcrypt]`
4. **配置**：`pydantic-settings` 管理 `.env`，`pyyaml` 管理 `config.yaml`
5. **日志**：标准库 `logging` + `TimedRotatingFileHandler`
6. **前端**：Vite + React 18 + AntD 5，路由用 React Router v6
7. **小程序**：微信原生，骨架仅 app.js/json/wxss
8. **插件机制**：第一版只做扫描和 manifest 解析，license 校验留接口不实现
9. **Alembic**：初始迁移一次性建全部表，后续模块增量迁移
10. **不实现**：任何业务 CRUD、RBAC 中间件、权限校验装饰器（留接口），这些是后续模块

---

## 五、Verification Steps

完成后验证：

1. `cd backend && pip install -r requirements.txt && alembic upgrade head` → 数据库表创建成功
2. `cd backend && uvicorn app.main:app --reload` → 服务启动无报错
3. `curl http://localhost:8000/healthz` → 返回健康状态 JSON
4. `curl http://localhost:8000/api/v1/` → 返回统一响应体
5. `cd frontend && npm install && npm run dev` → 前端启动，访问 localhost:5173 看到 AntD 布局
6. 目录树与方案 3.3 节一致
7. `extensions/` 目录存在且 `.gitkeep` 在位
8. `.env.example` 和 `config.yaml.example` 存在
9. `docker-compose up -d` → 全部服务启动成功
10. `alembic current` → 显示当前迁移版本

---

## 六、后续步骤（骨架确认后再推进）

1. 用户与权限模块（P0-1）
2. 点位管理（P0-2）
3. 小程序巡检打卡（P0-3）
4. 隐患与工单闭环（P0-4）
5. 设备维保（P0-5）
6. 报表导出（P0-6）
7. 通知（P0-7）
8. 系统设置（P0-8）
9. 插件机制完善 + 扩展包
