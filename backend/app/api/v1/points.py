from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import SysUser
from app.schemas.point import (
    CategoryCreate, CategoryOut, CategoryUpdate, PointCreate, PointListOut, PointOut, PointUpdate,
)
from app.services.point_service import (
    create_category, create_point, delete_category, delete_point,
    list_categories, list_points, update_category, update_point,
)

router = APIRouter(tags=["points"])


@router.get("/point-categories", response_model=list[CategoryOut])
async def get_categories(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_categories(db)


@router.post("/point-categories", response_model=CategoryOut)
async def add_category(
    data: CategoryCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return create_category(db, data)


@router.put("/point-categories/{cat_id}", response_model=CategoryOut)
async def edit_category(
    cat_id: int,
    data: CategoryUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return update_category(db, cat_id, data)


@router.delete("/point-categories/{cat_id}")
async def remove_category(
    cat_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    delete_category(db, cat_id)
    return {"code": 0, "msg": "ok"}


@router.get("/points", response_model=PointListOut)
async def get_points(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    category_id: int | None = None,
    keyword: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_points(db, page, size, category_id, keyword, status)


@router.post("/points", response_model=PointOut)
async def add_point(
    data: PointCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return create_point(db, data)


@router.get("/points/resolve-qr")
async def resolve_qr(
    token: str,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    from app.services.point_service import resolve_qr_token
    return resolve_qr_token(db, token)


@router.get("/points/{point_id}", response_model=PointOut)
async def get_point(
    point_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    from app.services.point_service import get_point_detail
    return get_point_detail(db, point_id)


@router.put("/points/{point_id}", response_model=PointOut)
async def edit_point(
    point_id: int,
    data: PointUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return update_point(db, point_id, data)


@router.delete("/points/{point_id}")
async def remove_point(
    point_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    delete_point(db, point_id)
    return {"code": 0, "msg": "ok"}
