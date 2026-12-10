"""语义化版本比较。"""
from __future__ import annotations


def parse_version(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split(".") if x.isdigit())


def meets(core_version: str, min_version: str) -> bool:
    return parse_version(core_version) >= parse_version(min_version)
