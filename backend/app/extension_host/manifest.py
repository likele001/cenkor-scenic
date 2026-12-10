"""扩展清单解析与校验。"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field, field_validator

_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")

SCHEMA_EXTENSION = "cenkor-extension/1"


class ExtensionManifest(BaseModel):
    """扩展清单（cenkor-admin v2 契约 + scenic 内部扩展字段）。"""
    manifest_schema: str = Field(SCHEMA_EXTENSION, alias="schema")
    key: str = Field(..., pattern=r"^[a-z][a-z0-9_]{1,63}$")
    name: str = Field(..., min_length=1, max_length=128)
    version: str = Field(..., pattern=r"^\d+\.\d+\.\d+")
    product: str | None = None
    summary: str | None = None
    description: str | None = None
    category: str | None = None
    author: dict | None = None
    icon: str | None = None
    permissions: list[Any] = Field(default_factory=list)
    dependencies: list[Any] | dict | None = None

    # scenic 内部扩展
    routes: list[dict] = Field(default_factory=list)
    events: list[str] = Field(default_factory=list)
    tasks: dict | None = None
    data: dict | None = None
    frontend: dict | None = None
    hooks: list[str] = Field(default_factory=list)
    menus: list[dict] = Field(default_factory=list)

    model_config = {"populate_by_name": True}

    @field_validator("permissions", mode="before")
    @classmethod
    def _normalize_permissions(cls, v: Any) -> Any:
        """兼容 v1（字符串数组）与 v2（{code,name} 对象数组）两种形态。"""
        if isinstance(v, list):
            return [p.get("code") if isinstance(p, dict) else p for p in v]
        return v

    @classmethod
    def from_dict(cls, data: dict) -> "ExtensionManifest":
        known = {f for f in cls.model_fields}
        known |= {"schema", "manifest_version", "schema_version", "dev_method", "vendor", "min_core_version"}
        unknown = set(data.keys()) - known
        if unknown:
            raise ValueError(f"manifest 含未知顶层键: {sorted(unknown)}")
        data = {k: v for k, v in data.items() if k in known or k in {"schema", "manifest_version", "schema_version", "dev_method", "vendor", "min_core_version"}}
        return cls(**data)


def _load_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return None


def parse_manifest(path: str | Path) -> ExtensionManifest | None:
    path = Path(path)
    if not path.is_file():
        return None
    data = _load_json(path)
    if not data:
        return None
    try:
        return ExtensionManifest.from_dict(data)
    except Exception:
        return None


def discover(extensions_dir: str | Path, *, product: str | None = None) -> dict[str, dict]:
    """扫描扩展目录，返回 {key: {path, manifest}}。"""
    base = Path(extensions_dir)
    if not base.is_dir():
        return {}
    out: dict[str, dict] = {}
    for child in sorted(base.iterdir()):
        if not child.is_dir() or child.name.startswith((".", "_")):
            continue
        manifest_path = child / "manifest.json"
        manifest = parse_manifest(manifest_path)
        if manifest is None:
            continue
        if product and manifest.product and manifest.product != product:
            continue
        out[manifest.key] = {"path": child, "manifest": manifest}
    return out
