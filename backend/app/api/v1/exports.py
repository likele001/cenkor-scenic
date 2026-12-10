from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.dependencies import get_current_user, get_db
from app.models.export_task import ExportTask
from app.models.file_object import FileObject
from app.models.user import SysUser
from app.schemas.export import ExportRequest, ExportTaskOut
from app.services.export_service import create_export

router = APIRouter(prefix="/exports", tags=["exports"])


@router.post("/create", response_model=ExportTaskOut)
async def create_export_task(
    data: ExportRequest,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    task = create_export(db, data, user)
    return task


@router.get("/tasks", response_model=list[ExportTaskOut])
async def list_tasks(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return db.query(ExportTask).filter(ExportTask.user_id == user.id).order_by(ExportTask.created_at.desc()).limit(20).all()


@router.get("/download/{file_id}")
async def download_export(
    file_id: str,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    fobj = db.query(FileObject).filter(FileObject.id == int(file_id)).first()
    if not fobj:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("File not found")
    from pathlib import Path
    filepath = Path(fobj.path)
    if not filepath.exists():
        raise NotFoundException("File not found on disk")
    return FileResponse(str(filepath), filename=filepath.name, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
