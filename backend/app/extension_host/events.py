"""扩展事件总线。"""
from __future__ import annotations

import asyncio
import threading
from collections import defaultdict
from typing import Any, Callable

from app.core.logging import _app_logger

NotifyHandler = Callable[[dict], Any]
InterceptHandler = Callable[[dict], dict | None]


class EventBus:
    def __init__(self) -> None:
        self._notify: dict[str, list[tuple[str, NotifyHandler]]] = defaultdict(list)
        self._intercept: dict[str, list[tuple[str, InterceptHandler]]] = defaultdict(list)
        self._lock = threading.Lock()

    def register(self, key: str, events: dict[str, list[str]]) -> None:
        with self._lock:
            for phase, names in events.items():
                for name in names:
                    self._clear_handler(key, phase, name)
                    handler = getattr(__import__(f"extensions.{key}.events", fromlist=["events"]), f"on_{name}", None)
                    if handler is None:
                        continue
                    if phase == "notify":
                        self._notify[name].append((key, handler))
                    elif phase == "intercept":
                        self._intercept[name].append((key, handler))

    def _clear_handler(self, key: str, phase: str, name: str) -> None:
        bucket = self._notify if phase == "notify" else self._intercept
        bucket[name] = [(k, h) for k, h in bucket.get(name, []) if k != key]

    def emit_notify(self, name: str, payload: dict) -> None:
        for key, handler in list(self._notify.get(name, [])):
            try:
                result = handler(payload)
                if asyncio.iscoroutine(result):
                    asyncio.create_task(result)
            except Exception:
                _app_logger.exception("扩展 %s notify 钩子 %s 异常", key, name)

    def emit_intercept(self, name: str, payload: dict) -> dict | None:
        for key, handler in list(self._intercept.get(name, [])):
            try:
                result = handler(payload)
                if asyncio.iscoroutine(result):
                    result = asyncio.get_event_loop().run_until_complete(result)
                if result:
                    return result
            except Exception:
                _app_logger.exception("扩展 %s intercept 钩子 %s 异常(放行)", key, name)
        return None


event_bus = EventBus()
