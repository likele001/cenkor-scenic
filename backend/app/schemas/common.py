from typing import Any

from pydantic import BaseModel


class PageParams(BaseModel):
    page: int = 1
    size: int = 20


class PageResult(BaseModel):
    total: int
    list: list[Any]
