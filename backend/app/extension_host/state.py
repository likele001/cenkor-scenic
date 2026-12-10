"""扩展运行时状态（单例）。"""
from __future__ import annotations

import json
import os
import threading
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.core.logging import _app_logger

_STATE_DIR = Path(settings.STORAGE_LOCAL_PATH) / "extensions" / ".state"
_STATE_DIR.mkdir(parents=True, exist_ok=True)

_lock = threading.RLock()
_cache: dict[str, dict] = {}
_entitlement: dict[str, dict] = {}
_entitlement_meta: dict[str, Any] = {"synced_at": None, "enforced": False}
_overrides: dict[str, dict] = {}


def _load(name: str) -> dict:
    path = _STATE_DIR / name
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


def _save(name: str, data: dict) -> None:
    path = _STATE_DIR / name
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


class ExtensionRuntime:
    def __init__(self) -> None:
        self._load_all()

    def _load_all(self) -> None:
        global _cache, _entitlement, _overrides, _entitlement_meta
        with _lock:
            _cache = _load("registry.json")
            _entitlement = _load("entitlements.json")
            _overrides = _load("overrides.json")
            _entitlement_meta = _load("entitlement_meta.json")

    def is_installed(self, key: str) -> bool:
        with _lock:
            return key in _cache

    def is_enabled(self, key: str) -> bool:
        with _lock:
            if key not in _cache:
                return False
            override = _overrides.get(key, {})
            if override.get("override") == "disabled":
                return False
            if _entitlement_meta.get("enforced"):
                ent = _entitlement.get(key)
                if not ent or ent.get("state") != "active":
                    if not self._is_local_allow(key):
                        return False
            return True

    def _is_local_allow(self, key: str) -> bool:
        local_allow = getattr(settings, "EXTENSIONS_LOCAL_ALLOW", [])
        return isinstance(local_allow, list) and key in local_allow

    def get_entitlement(self, key: str) -> dict | None:
        with _lock:
            return _entitlement.get(key)

    def set_entitlement_snapshot(self, snapshot: dict, *, synced_at: str | None = None, enforced: bool = True) -> None:
        global _entitlement, _entitlement_meta
        with _lock:
            _entitlement = dict(snapshot)
            _entitlement_meta = {"synced_at": synced_at, "enforced": enforced}
            _save("entitlements.json", _entitlement)
            _save("entitlement_meta.json", _entitlement_meta)

    def set_override(self, key: str, override: str) -> None:
        global _overrides
        with _lock:
            _overrides[key] = {"override": override}
            _save("overrides.json", _overrides)

    def register(self, key: str, info: dict) -> None:
        with _lock:
            _cache[key] = info
            _save("registry.json", _cache)

    def list_enabled(self) -> list[str]:
        return [k for k in _cache if self.is_enabled(k)]

    def list_installed(self) -> list[str]:
        return list(_cache.keys())


runtime = ExtensionRuntime()
