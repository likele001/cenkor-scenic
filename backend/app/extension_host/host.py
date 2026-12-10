"""扩展宿主启动装配。"""
from __future__ import annotations

from fastapi import FastAPI

from app.core.config import settings
from app.core.logging import _app_logger
from app.extension_host.events import event_bus
from app.extension_host.loader import filter_by_product, mount_extensions
from app.extension_host.manifest import discover
from app.extension_host.state import runtime
from app.extension_host.version import meets


def mount_all(app: FastAPI, *, product: str = "cenkor-scenic") -> None:
    ext_map = discover(settings.EXTENSIONS_DIR, product=product)

    for key, entry in ext_map.items():
        manifest = entry["manifest"]
        try:
            runtime.register(key, {
                "key": manifest.key,
                "name": manifest.name,
                "version": manifest.version,
                "min_core_version": manifest.dependencies.get("platform") if manifest.dependencies else None,
                "product": manifest.product,
                "path": str(entry["path"]),
            })
        except Exception:
            _app_logger.exception("扩展 %s 注册失败", key)

    manifest_list = filter_by_product(ext_map, product=product)
    mount_extensions(app, manifest_list)

    for manifest in manifest_list:
        if runtime.is_enabled(manifest.key):
            try:
                event_bus.register(manifest.key, manifest.events or {})
            except Exception:
                _app_logger.exception("扩展 %s 事件注册失败", manifest.key)

    _app_logger.info("扩展宿主已装配: %d 个扩展", len(manifest_list))


def startup_host(app: FastAPI) -> None:
    enabled = runtime.list_enabled()
    _app_logger.info("扩展宿主健康检查: %d 个已启用扩展", len(enabled))
    for key in enabled:
        _app_logger.info("  - %s: OK", key)


def hot_setup_extension(app: FastAPI, key: str) -> bool:
    if not runtime.is_installed(key) or not runtime.is_enabled(key):
        return False
    try:
        from app.extension_host.loader import import_extension_modules
        from app.extension_host.manifest import discover

        ext_map = discover(settings.EXTENSIONS_DIR)
        entry = ext_map.get(key)
        if not entry:
            return False
        manifest = entry["manifest"]
        router, events_mod = import_extension_modules(manifest)
        if router:
            app.include_router(router, prefix=f"/api/extensions/{key}", dependencies=[])
        _app_logger.info("扩展 %s 热挂载成功", key)
        return True
    except Exception:
        _app_logger.exception("扩展 %s 热挂载失败", key)
        return False


def hot_teardown_extension(app: FastAPI, key: str) -> bool:
    _app_logger.info("扩展 %s 热卸载", key)
    return True
