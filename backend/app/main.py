from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys

from app.api.v1.router import api_router
from app.core.config import settings
from app.core.exceptions import AppException, app_exception_handler, generic_exception_handler
from app.core.logging import _app_logger, _error_logger
from app.core.response import success_response

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# 扩展宿主装配（薄宿主 + 热插拔，import 时执行）
try:
    from app.extension_host import mount_all, startup_host
    mount_all(app, product="cenkor-scenic")
    startup_host(app)
except Exception as e:
    _error_logger.error(f"Extension host failed: {e}")


@app.on_event("startup")
async def startup():
    _app_logger.info(f"{settings.APP_NAME} v{settings.APP_VERSION} starting...")

    # 自动执行 Alembic 迁移
    import subprocess
    import os
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        result = subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            cwd=backend_dir,
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            _app_logger.info("Database migrations up to date.")
        else:
            _error_logger.error(f"Alembic migration failed: {result.stderr}")
    except FileNotFoundError:
        _app_logger.warning("Alembic not found, skipping auto-migration (run manually: alembic upgrade head)")
    except Exception as e:
        _error_logger.error(f"Auto-migration error: {e}")

    # 种子数据（首次启动自动初始化）
    try:
        from app.core.seed import seed_all
        seed_all()
    except Exception as e:
        _error_logger.error(f"Seed failed: {e}")


@app.on_event("shutdown")
async def shutdown():
    _app_logger.info(f"{settings.APP_NAME} shutting down...")


app.include_router(api_router)


@app.get("/")
async def root():
    return success_response(data={"name": settings.APP_NAME, "version": settings.APP_VERSION})
