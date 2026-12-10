import json
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ValidationException
from app.models.hazard import Hazard
from app.models.inspection import Inspection
from app.models.point import Point
from app.services.notification_service import notify_users
from app.models.work_order import WorkOrder, WorkOrderLog, WorkOrderRepair
from app.schemas.hazard import (
    DispatchRequest, HazardCreate, HazardListOut, HazardOut,
    ReviewRequest, RepairRequest, WorkOrderListOut, WorkOrderLogOut, WorkOrderOut,
)

# 状态机: pending → repairing → reviewing → closed
#          repairing → reviewing (驳回回维修中)
#          * → cancelled
TRANSITIONS = {
    "pending": {"repairing", "cancelled"},
    "repairing": {"reviewing", "cancelled"},
    "reviewing": {"closed", "repairing"},
    "closed": set(),
    "cancelled": set(),
}


def _gen_code(db: Session, prefix: str) -> str:
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    full_prefix = f"{prefix}-{today}-"
    last = db.query(func.max(getattr(WorkOrder if prefix == "YJ" else Hazard, "code"))).filter(
        getattr(WorkOrder if prefix == "YJ" else Hazard, "code").like(f"{full_prefix}%")
    ).scalar()
    seq = int(last.rsplit("-", 1)[1]) + 1 if last else 1
    return f"{full_prefix}{seq:04d}"


def create_hazard(db: Session, user_id: int, data: HazardCreate) -> Hazard:
    point = db.query(Point).filter(Point.id == data.point_id, Point.deleted_at.is_(None)).first()
    if not point:
        raise NotFoundException("Point not found")

    hazard = Hazard(
        code=_gen_code(db, "YJ"),
        point_id=data.point_id,
        inspection_id=data.inspection_id,
        category=data.category,
        risk_level=data.risk_level,
        description=data.description,
        reporter_id=user_id,
    )
    db.add(hazard)
    db.flush()

    order = WorkOrder(
        code=_gen_code(db, "GD"),
        hazard_id=hazard.id,
        point_id=data.point_id,
        status="pending",
    )
    db.add(order)
    db.commit()
    db.refresh(hazard)
    return hazard


def list_hazards(
    db: Session, page: int = 1, size: int = 20,
    risk_level: str | None = None, status: str | None = None,
) -> HazardListOut:
    q = db.query(Hazard)
    if risk_level:
        q = q.filter(Hazard.risk_level == risk_level)
    total = q.count()
    items = q.order_by(Hazard.created_at.desc()).offset((page - 1) * size).limit(size).all()

    point_ids = {h.point_id for h in items}
    points = {p.id: p.name for p in db.query(Point).filter(Point.id.in_(point_ids)).all()} if point_ids else {}

    result = []
    for h in items:
        out = HazardOut.model_validate(h)
        out.point_name = points.get(h.point_id)
        order = db.query(WorkOrder).filter(WorkOrder.hazard_id == h.id).first()
        out.work_order_code = order.code if order else None
        result.append(out)
    return HazardListOut(total=total, list=result)


def get_hazard(db: Session, hazard_id: int) -> Hazard:
    hazard = db.query(Hazard).filter(Hazard.id == hazard_id).first()
    if not hazard:
        raise NotFoundException("Hazard not found")
    return hazard


def dispatch_order(db: Session, order_id: int, data: DispatchRequest) -> WorkOrder:
    order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
    if not order:
        raise NotFoundException("Work order not found")
    if order.status != "pending":
        raise ValidationException(f"Order status is {order.status}, cannot dispatch")

    if not data.assignee_ids:
        raise ValidationException("At least one assignee required")

    order.status = "repairing"
    order.assignee_ids = json.dumps(data.assignee_ids)
    order.deadline = datetime.now(timezone.utc) + timedelta(hours=data.deadline_hours)

    db.add(WorkOrderLog(
        order_id=order.id, from_status="pending", to_status="repairing",
        operator_id=0, remark=data.remark or "",
    ))
    db.commit()
    db.refresh(order)

    try:
        notify_users(db, data.assignee_ids, "work_order_dispatch",
                     f"新工单：{order.code}", f"工单 {order.code} 已派发给您，请尽快处理", "work_order", str(order.id))
    except Exception:
        pass
    return order


def submit_repair(db: Session, order_id: int, user_id: int, data: RepairRequest) -> WorkOrder:
    order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
    if not order:
        raise NotFoundException("Work order not found")
    if order.status != "repairing":
        raise ValidationException(f"Order status is {order.status}, cannot submit repair")

    existing = db.query(WorkOrderRepair).filter(WorkOrderRepair.order_id == order_id).first()
    if existing:
        existing.solution = data.solution
        existing.materials = data.materials
        existing.cost = data.cost
        existing.remark = data.remark
        existing.finish_at = datetime.now(timezone.utc)
    else:
        db.add(WorkOrderRepair(
            order_id=order_id, solution=data.solution, materials=data.materials,
            cost=data.cost, remark=data.remark, finish_at=datetime.now(timezone.utc),
        ))

    order.status = "reviewing"
    db.add(WorkOrderLog(
        order_id=order.id, from_status="repairing", to_status="reviewing",
        operator_id=user_id, remark=data.remark or "",
    ))
    db.commit()
    db.refresh(order)
    return order


def review_order(db: Session, order_id: int, user_id: int, data: ReviewRequest) -> WorkOrder:
    order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
    if not order:
        raise NotFoundException("Work order not found")
    if order.status != "reviewing":
        raise ValidationException(f"Order status is {order.status}, cannot review")

    if data.passed:
        order.status = "closed"
        order.closed_at = datetime.now(timezone.utc)
        db.add(WorkOrderLog(
            order_id=order.id, from_status="reviewing", to_status="closed",
            operator_id=user_id, remark=data.remark or "",
        ))
        try:
            assignee_ids = json.loads(order.assignee_ids) if order.assignee_ids else []
            notify_users(db, assignee_ids, "work_order_completed",
                        f"工单完成：{order.code}", f"工单 {order.code} 验收通过", "work_order", str(order.id))
        except Exception:
            pass
    else:
        if not data.remark:
            raise ValidationException("Rejection requires remark")
        order.status = "repairing"
        db.add(WorkOrderLog(
            order_id=order.id, from_status="reviewing", to_status="repairing",
            operator_id=user_id, remark=f"驳回: {data.remark}",
        ))
        try:
            assignee_ids = json.loads(order.assignee_ids) if order.assignee_ids else []
            notify_users(db, assignee_ids, "work_order_rejected",
                        f"工单驳回：{order.code}", f"工单 {order.code} 被驳回：{data.remark}，请继续维修", "work_order", str(order.id))
        except Exception:
            pass
    db.commit()
    db.refresh(order)
    return order


def cancel_order(db: Session, order_id: int, user_id: int, remark: str | None = None) -> WorkOrder:
    order = db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
    if not order:
        raise NotFoundException("Work order not found")
    if order.status in ("closed", "cancelled"):
        raise ValidationException(f"Order status is {order.status}, cannot cancel")

    old_status = order.status
    order.status = "cancelled"
    db.add(WorkOrderLog(
        order_id=order.id, from_status=old_status, to_status="cancelled",
        operator_id=user_id, remark=remark or "",
    ))
    db.commit()
    db.refresh(order)
    return order


def list_orders(
    db: Session, page: int = 1, size: int = 20,
    status: str | None = None, assignee_id: int | None = None,
    overdue: bool | None = None,
) -> WorkOrderListOut:
    q = db.query(WorkOrder)
    if status:
        q = q.filter(WorkOrder.status == status)
    if overdue is not None:
        q = q.filter(WorkOrder.overdue_flag == overdue)
    if assignee_id is not None:
        q = q.filter(WorkOrder.assignee_ids.contains(str(assignee_id)))
    total = q.count()
    orders = q.order_by(WorkOrder.created_at.desc()).offset((page - 1) * size).limit(size).all()

    result = []
    for o in orders:
        out = WorkOrderOut.model_validate(o)
        out.assignee_ids = json.loads(o.assignee_ids) if o.assignee_ids else []
        hazard = db.query(Hazard).filter(Hazard.id == o.hazard_id).first()
        if hazard:
            h_out = HazardOut.model_validate(hazard)
            point = db.query(Point).filter(Point.id == hazard.point_id).first()
            h_out.point_name = point.name if point else None
            out.hazard = h_out
        repair = db.query(WorkOrderRepair).filter(WorkOrderRepair.order_id == o.id).first()
        if repair:
            out.repair = {
                "solution": repair.solution, "materials": repair.materials,
                "cost": str(repair.cost) if repair.cost else None,
                "remark": repair.remark, "finish_at": repair.finish_at.isoformat() if repair.finish_at else None,
            }
        result.append(out)
    return WorkOrderListOut(total=total, list=result)


def get_order_logs(db: Session, order_id: int) -> list[WorkOrderLogOut]:
    logs = db.query(WorkOrderLog).filter(WorkOrderLog.order_id == order_id).order_by(WorkOrderLog.created_at).all()
    return [WorkOrderLogOut.model_validate(l) for l in logs]


def mark_overdue_orders(db: Session) -> int:
    now = datetime.now(timezone.utc)
    orders = db.query(WorkOrder).filter(
        WorkOrder.status.in_(["pending", "repairing", "reviewing"]),
        WorkOrder.deadline < now,
        WorkOrder.overdue_flag == False,
    ).all()
    for o in orders:
        o.overdue_flag = True
    db.commit()
    return len(orders)
