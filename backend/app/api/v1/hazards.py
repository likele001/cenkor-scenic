from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import SysUser
from app.schemas.hazard import (
    DispatchRequest, HazardCreate, HazardListOut, HazardOut,
    ReviewRequest, RepairRequest, WorkOrderListOut, WorkOrderLogOut,
)
from app.services.hazard_service import (
    cancel_order, create_hazard, dispatch_order, get_hazard,
    get_order_logs as svc_get_order_logs, list_hazards, list_orders, review_order, submit_repair,
)

router = APIRouter(tags=["hazards"])


@router.post("/hazards", response_model=HazardOut)
async def add_hazard(
    data: HazardCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return create_hazard(db, user.id, data)


@router.get("/hazards", response_model=HazardListOut)
async def get_hazards(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    risk_level: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_hazards(db, page, size, risk_level, status)


@router.get("/hazards/{hazard_id}", response_model=HazardOut)
async def get_hazard_detail(
    hazard_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_hazard(db, hazard_id)


@router.get("/work-orders", response_model=WorkOrderListOut)
async def get_orders(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    assignee_id: int | None = None,
    overdue: bool | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_orders(db, page, size, status, assignee_id, overdue)


@router.get("/work-orders/{order_id}/logs", response_model=list[WorkOrderLogOut])
def get_order_logs(
    order_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return svc_get_order_logs(db, order_id)


@router.post("/work-orders/{order_id}/dispatch")
async def dispatch(
    order_id: int,
    data: DispatchRequest,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    order = dispatch_order(db, order_id, data)
    return {"code": 0, "msg": "ok", "data": {"id": order.id, "status": order.status}}


@router.post("/work-orders/{order_id}/repair")
async def repair(
    order_id: int,
    data: RepairRequest,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    order = submit_repair(db, order_id, user.id, data)
    return {"code": 0, "msg": "ok", "data": {"id": order.id, "status": order.status}}


@router.post("/work-orders/{order_id}/review")
async def review(
    order_id: int,
    data: ReviewRequest,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    order = review_order(db, order_id, user.id, data)
    return {"code": 0, "msg": "ok", "data": {"id": order.id, "status": order.status}}


@router.post("/work-orders/{order_id}/cancel")
async def cancel(
    order_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    order = cancel_order(db, order_id, user.id)
    return {"code": 0, "msg": "ok", "data": {"id": order.id, "status": order.status}}
