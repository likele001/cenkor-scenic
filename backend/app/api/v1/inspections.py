from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import SysUser
from app.schemas.inspection import InspectionListOut, InspectionSubmit
from app.services.inspection_service import list_my_inspections, submit_inspection, today_pending

router = APIRouter(prefix="/inspections", tags=["inspections"])


@router.post("", response_model=dict)
async def create_inspection(
    data: InspectionSubmit,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    insp = submit_inspection(db, user.id, data)
    return {
        "code": 0,
        "msg": "ok",
        "data": {
            "id": insp.id,
            "point_id": insp.point_id,
            "result": insp.result,
            "gps_valid": insp.gps_valid,
            "created_at": insp.created_at.isoformat() if insp.created_at else None,
        },
    }


@router.get("/my", response_model=InspectionListOut)
async def my_inspections(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_my_inspections(db, user.id, page, size, date_from, date_to)


@router.get("/today-pending")
async def pending_today(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return {"code": 0, "msg": "ok", "data": today_pending(db, user.id)}
