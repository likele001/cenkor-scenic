import os
from typing import Any

from app.core.logging import _app_logger
from app.plugins.manifest import parse_manifest


def scan_extensions(extensions_dir: str = "extensions") -> list[dict]:
    extensions = []
    if not os.path.isdir(extensions_dir):
        _app_logger.info(f"Extensions directory {extensions_dir} not found, skipping")
        return extensions

    for name in sorted(os.listdir(extensions_dir)):
        ext_path = os.path.join(extensions_dir, name)
        if not os.path.isdir(ext_path):
            continue
        manifest_path = os.path.join(ext_path, "manifest.json")
        manifest = parse_manifest(manifest_path)
        if manifest is None:
            _app_logger.warning(f"Extension {name} has invalid or missing manifest.json, skipped")
            continue
        ext_info = {
            "id": manifest.id,
            "name": manifest.name,
            "version": manifest.version,
            "backend_entry": manifest.backend_entry,
            "frontend_asset": manifest.frontend_asset,
            "hooks": manifest.hooks,
            "path": ext_path,
        }
        extensions.append(ext_info)
        _app_logger.info(f"Extension loaded: {manifest.id} v{manifest.version}")

    return extensions
