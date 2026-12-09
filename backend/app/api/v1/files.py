import os
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user, get_db
from app.core.exceptions import ValidationException
from app.models.file_object import FileObject
from app.models.user import SysUser
from app.schemas.inspection import FileUploadOut

router = APIRouter(prefix="/files", tags=["files"])

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_SIZE = 5 * 1024 * 1024  # 5MB


@router.post("/upload", response_model=FileUploadOut)
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    if file.content_type not in ALLOWED_TYPES:
        raise ValidationException(f"File type {file.content_type} not allowed")

    content = await file.read()
    if len(content) > MAX_SIZE:
        raise ValidationException("File too large (max 5MB)")

    ext_map = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif"}
    ext = ext_map.get(file.content_type, ".bin")
    filename = f"{uuid.uuid4().hex}{ext}"

    upload_dir = Path(settings.STORAGE_LOCAL_PATH) / "inspections"
    upload_dir.mkdir(parents=True, exist_ok=True)
    filepath = upload_dir / filename
    filepath.write_bytes(content)

    fobj = FileObject(
        biz_type="inspection",
        storage="local",
        path=str(filepath),
        url=f"/uploads/inspections/{filename}",
        size=len(content),
        mime=file.content_type,
    )
    db.add(fobj)
    db.commit()
    db.refresh(fobj)

    return FileUploadOut(file_id=str(fobj.id), url=fobj.url)
