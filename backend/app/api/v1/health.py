from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.response import success_response
from app.plugins.loader import scan_extensions

router = APIRouter()


def get_db():
    from app.core.database import SessionLocal
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/healthz")
async def health_check():
    checks = {}
    checks["app"] = {"status": "ok", "version": settings.APP_VERSION}

    try:
        from app.core.database import engine
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        checks["database"] = {"status": "ok"}
    except Exception as e:
        checks["database"] = {"status": "error", "detail": str(e)}

    try:
        import redis
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        checks["redis"] = {"status": "ok"}
    except Exception:
        checks["redis"] = {"status": "unavailable"}

    try:
        import os
        test_path = os.path.join(settings.STORAGE_LOCAL_PATH, ".healthz_test")
        os.makedirs(settings.STORAGE_LOCAL_PATH, exist_ok=True)
        with open(test_path, "w") as f:
            f.write("ok")
        os.remove(test_path)
        checks["storage"] = {"status": "ok"}
    except Exception as e:
        checks["storage"] = {"status": "error", "detail": str(e)}

    try:
        extensions = scan_extensions()
        checks["extensions"] = {"status": "ok", "loaded": len(extensions), "list": extensions}
    except Exception as e:
        checks["extensions"] = {"status": "error", "detail": str(e)}

    all_ok = all(c["status"] in ("ok", "unavailable") for c in checks.values())
    return success_response(data={"checks": checks, "all_ok": all_ok})
