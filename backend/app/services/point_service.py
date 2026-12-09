import secrets
from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ValidationException
from app.models.inspection import Inspection
from app.models.point import Point
from app.models.point_category import PointCategory
from app.schemas.point import (
    CategoryCreate, CategoryOut, CategoryUpdate, PointCreate, PointListOut, PointOut, PointUpdate,
)


def create_category(db: Session, data: CategoryCreate) -> PointCategory:
    cat = PointCategory(name=data.name, icon=data.icon, sort=data.sort)
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


def update_category(db: Session, cat_id: int, data: CategoryUpdate) -> PointCategory:
    cat = db.query(PointCategory).filter(PointCategory.id == cat_id).first()
    if not cat:
        raise NotFoundException("Category not found")
    if data.name is not None:
        cat.name = data.name
    if data.icon is not None:
        cat.icon = data.icon
    if data.sort is not None:
        cat.sort = data.sort
    db.commit()
    db.refresh(cat)
    return cat


def delete_category(db: Session, cat_id: int) -> None:
    cat = db.query(PointCategory).filter(PointCategory.id == cat_id).first()
    if not cat:
        raise NotFoundException("Category not found")
    if cat.is_builtin:
        raise ValidationException("Cannot delete built-in category")
    count = db.query(Point).filter(Point.category_id == cat_id).count()
    if count > 0:
        raise ValidationException(f"Category has {count} points, reassign first")
    db.delete(cat)
    db.commit()


def list_categories(db: Session) -> list[CategoryOut]:
    cats = db.query(PointCategory).order_by(PointCategory.sort, PointCategory.id).all()
    return [CategoryOut.model_validate(c) for c in cats]


def create_point(db: Session, data: PointCreate) -> Point:
    cat = db.query(PointCategory).filter(PointCategory.id == data.category_id).first()
    if not cat:
        raise ValidationException("Category not found")

    point = Point(
        category_id=data.category_id,
        org_unit_id=data.org_unit_id,
        name=data.name,
        address=data.address,
        lng=data.lng,
        lat=data.lat,
        cycle_type=data.cycle_type,
        cycle_value=data.cycle_value,
        risk_level=data.risk_level,
        owner_id=data.owner_id,
        qr_token=secrets.token_urlsafe(16),
        status="active",
    )
    db.add(point)
    db.commit()
    db.refresh(point)
    return point


def update_point(db: Session, point_id: int, data: PointUpdate) -> Point:
    point = db.query(Point).filter(Point.id == point_id, Point.deleted_at.is_(None)).first()
    if not point:
        raise NotFoundException("Point not found")

    for field in ("category_id", "org_unit_id", "name", "address", "lng", "lat",
                  "cycle_type", "cycle_value", "risk_level", "owner_id", "status"):
        val = getattr(data, field, None)
        if val is not None:
            setattr(point, field, val)
    db.commit()
    db.refresh(point)
    return point


def delete_point(db: Session, point_id: int) -> None:
    point = db.query(Point).filter(Point.id == point_id, Point.deleted_at.is_(None)).first()
    if not point:
        raise NotFoundException("Point not found")
    point.status = "disabled"
    db.commit()


def list_points(
    db: Session, page: int = 1, size: int = 20,
    category_id: int | None = None, keyword: str | None = None, status: str | None = None,
) -> PointListOut:
    q = db.query(Point).filter(Point.deleted_at.is_(None))
    if category_id:
        q = q.filter(Point.category_id == category_id)
    if status:
        q = q.filter(Point.status == status)
    if keyword:
        q = q.filter(Point.name.contains(keyword))
    total = q.count()
    points = q.order_by(Point.id.desc()).offset((page - 1) * size).limit(size).all()

    cat_ids = {p.category_id for p in points}
    cats = {c.id: c.name for c in db.query(PointCategory).filter(PointCategory.id.in_(cat_ids)).all()} if cat_ids else {}

    result = []
    for p in points:
        out = PointOut.model_validate(p)
        out.category_name = cats.get(p.category_id)
        last = db.query(func.max(Inspection.created_at)).filter(Inspection.point_id == p.id).scalar()
        out.last_inspected_at = last
        result.append(out)
    return PointListOut(total=total, list=result)


def get_point_detail(db: Session, point_id: int) -> Point:
    point = db.query(Point).filter(Point.id == point_id, Point.deleted_at.is_(None)).first()
    if not point:
        raise NotFoundException("Point not found")
    return point


def resolve_qr_token(db: Session, token: str) -> dict:
    point = db.query(Point).filter(Point.qr_token == token, Point.deleted_at.is_(None)).first()
    if not point:
        raise NotFoundException("Invalid QR code")
    cat = db.query(PointCategory).filter(PointCategory.id == point.category_id).first()
    return {
        "code": 0,
        "msg": "ok",
        "data": {
            "id": point.id,
            "name": point.name,
            "category_name": cat.name if cat else None,
            "address": point.address,
            "risk_level": point.risk_level,
            "cycle_type": point.cycle_type,
        },
    }
