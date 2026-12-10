"""cenkor-scenic 扩展宿主 — 薄宿主 + 热插拔。"""
from .host import mount_all, startup_host, hot_setup_extension, hot_teardown_extension
from .state import runtime
from .events import event_bus

__all__ = ["mount_all", "startup_host", "hot_setup_extension", "hot_teardown_extension", "runtime", "event_bus"]
