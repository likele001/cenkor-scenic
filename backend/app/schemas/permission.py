from typing import Optional

from pydantic import BaseModel


class PermissionOut(BaseModel):
    id: int
    code: str
    name: str
    module: str
    type: str
    parent_id: Optional[int] = None

    class Config:
        from_attributes = True
