from dataclasses import dataclass, field
from typing import Any

from app.core.logging import _app_logger


@dataclass
class ExtensionManifest:
    id: str
    name: str
    version: str
    author: str = ""
    min_core_version: str = "0.1.0"
    backend_entry: str = ""
    frontend_asset: str = ""
    migrations: list[str] = field(default_factory=list)
    permissions: list[dict] = field(default_factory=list)
    menus: list[dict] = field(default_factory=list)
    hooks: list[str] = field(default_factory=list)


def parse_manifest(manifest_path: str) -> ExtensionManifest | None:
    import json
    import os

    if not os.path.exists(manifest_path):
        return None
    try:
        with open(manifest_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        return ExtensionManifest(
            id=raw["id"],
            name=raw["name"],
            version=raw["version"],
            author=raw.get("author", ""),
            min_core_version=raw.get("min_core_version", "0.1.0"),
            backend_entry=raw.get("backend_entry", ""),
            frontend_asset=raw.get("frontend_asset", ""),
            migrations=raw.get("migrations", []),
            permissions=raw.get("permissions", []),
            menus=raw.get("menus", []),
            hooks=raw.get("hooks", []),
        )
    except Exception as e:
        _app_logger.warning(f"Failed to parse manifest {manifest_path}: {e}")
        return None
