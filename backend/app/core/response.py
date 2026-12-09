import uuid
from typing import Any, Optional


def success_response(data: Any = None, msg: str = "ok") -> dict:
    return {
        "code": 0,
        "msg": msg,
        "data": data,
        "trace_id": str(uuid.uuid4()),
    }


def error_response(code: int, msg: str, data: Any = None) -> dict:
    return {
        "code": code,
        "msg": msg,
        "data": data,
        "trace_id": str(uuid.uuid4()),
    }
