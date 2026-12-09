from collections import defaultdict
from typing import Any, Callable

from app.core.logging import _app_logger

INSPECTION_AFTER_SUBMIT = "inspection.after_submit"
HAZARD_AFTER_CREATE = "hazard.after_create"
WORKORDER_AFTER_CLOSE = "workorder.after_close"
REPORT_BEFORE_EXPORT = "report.before_export"
DASHBOARD_WIDGETS = "dashboard.widgets"
NAV_MENUS = "nav.menus"
AUTH_USER_PROVIDERS = "auth.user_providers"


class HookRegistry:
    def __init__(self):
        self._hooks: dict[str, list[Callable]] = defaultdict(list)

    def register(self, hook_name: str, callback: Callable):
        self._hooks[hook_name].append(callback)
        _app_logger.debug(f"Hook registered: {hook_name}")

    def trigger(self, hook_name: str, payload: Any = None) -> list[Any]:
        results = []
        for callback in self._hooks.get(hook_name, []):
            try:
                results.append(callback(payload))
            except Exception as e:
                _app_logger.error(f"Hook {hook_name} callback error: {e}")
        return results

    def list_hooks(self) -> dict[str, int]:
        return {name: len(cbs) for name, cbs in self._hooks.items()}


hook_registry = HookRegistry()
