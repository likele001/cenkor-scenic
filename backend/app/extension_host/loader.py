"""扩展路由挂载 + 授权门控。"""
from __future__ import annotations

import importlib
from typing import Any

from fastapi import Depends, HTTPException

from app.core.dependencies import get_current_user
from app.core.logging import _app_logger
from app.extension_host.manifest import ExtensionManifest, discover
from app.extension_host.state import runtime


class _RequireExtension:
    def __init__(self, key: str) -> None:
        self.key = key

    async def __call__(self, user: Any = Depends(get_current_user)) -> Any:
        if not runtime.is_enabled(self.key):
            raise HTTPException(status_code=403, detail="扩展未授权或已禁用，请联系管理员检查授权状态")
        return user


def require_extension(key: str):
    return Depends(_RequireExtension(key))


def import_extension_modules(manifest: ExtensionManifest):
    """动态导入扩展模块，返回 (router, events_module)。"""
    try:
        mod = importlib.import_module(f"extensions.{manifest.key}.router")
        router = getattr(mod, "router", None)
    except Exception:
        router = None
    events_mod = None
    return router, events_mod


def mount_extensions(app, manifest_list: list[ExtensionManifest], prefix: str = "/api/extensions") -> None:
    """挂载已启用扩展的路由。"""
    for manifest in manifest_list:
        if not runtime.is_enabled(manifest.key):
            _app_logger.info("扩展 %s 未启用，跳过挂载", manifest.key)
            continue
        try:
            router, _ = import_extension_modules(manifest)
            if router is None:
                _app_logger.warning("扩展 %s 未导出 router，跳过", manifest.key)
                continue
            app.include_router(
                router,
                prefix=f"{prefix}/{manifest.key}",
                dependencies=[require_extension(manifest.key)],
            )
            _app_logger.info("扩展 %s v%s 路由已挂载", manifest.key, manifest.version)
        except Exception:
            _app_logger.exception("扩展 %s 挂载失败", manifest.key)


def filter_by_product(ext_map: dict[str, dict], *, product: str | None = None) -> list[ExtensionManifest]:
    if not product:
        return [v["manifest"] for v in ext_map.values()]
    return [v["manifest"] for v in ext_map.values() if not v["manifest"].product or v["manifest"].product == product]
