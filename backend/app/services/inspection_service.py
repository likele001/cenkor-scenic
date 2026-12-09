import math
from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ValidationException
from app.models.inspection import Inspection, InspectionPhoto
from app.models.point import Point
from app.schemas.inspection import InspectionListOut, InspectionOut, InspectionSubmit


GPS_RADIUS_M = 200  # default 200m


def _haversine(lng1, lat1, lng2, lat2) -> float:
    R = 6371000
    rlat1, rlat2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlng = math.radians(lng2 - lng1)
    a = math.sin(dlat / 2) ** 2 + math.cos(rlat1) * math.cos(rlat2) * math.sin(dlng / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


def submit_inspection(
    db: Session, user_id: int, data: InspectionSubmit,
    gps_enabled: bool = True, gps_radius: int = GPS_RADIUS_M,
) -> Inspection:
    point = db.query(Point).filter(Point.id == data.point_id, Point.deleted_at.is_(None)).first()
    if not point:
        raise NotFoundException("Point not found")
    if point.status != "active":
        raise ValidationException("Point is disabled")

    gps_valid = True
    if gps_enabled and data.lng is not None and data.lat is not None and point.lng and point.lat:
        dist = _haversine(float(data.lng), float(data.lat), float(point.lng), float(point.lat))
        gps_valid = dist <= gps_radius

    insp = Inspection(
        point_id=data.point_id,
        user_id=user_id,
        result=data.result,
        remark=data.remark,
        lng=data.lng,
        lat=data.lat,
        gps_valid=gps_valid,
    )
    db.add(insp)
    db.flush()

    for i, fid in enumerate(data.file_ids):
        db.add(InspectionPhoto(inspection_id=insp.id, file_id=fid, sort=i))

    db.commit()
    db.refresh(insp)
    return insp


def list_my_inspections(
    db: Session, user_id: int, page: int = 1, size: int = 20,
    date_from: datetime | None = None, date_to: datetime | None = None,
) -> InspectionListOut:
    q = db.query(Inspection).filter(Inspection.user_id == user_id)
    if date_from:
        q = q.filter(Inspection.created_at >= date_from)
    if date_to:
        q = q.filter(Inspection.created_at <= date_to)
    total = q.count()
    items = q.order_by(Inspection.created_at.desc()).offset((page - 1) * size).limit(size).all()

    point_ids = {i.point_id for i in items}
    points = {p.id: p.name for p in db.query(Point).filter(Point.id.in_(point_ids)).all()} if point_ids else {}
    insp_ids = [i.id for i in items]
    photos_map: dict[int, list[str]] = {}
    if insp_ids:
        rows = db.query(InspectionPhoto).filter(InspectionPhoto.inspection_id.in_(insp_ids)).all()
        for r in rows:
            photos_map.setdefault(r.inspection_id, []).append(r.file_id)

    result = []
    for i in items:
        out = InspectionOut.model_validate(i)
        out.point_name = points.get(i.point_id)
        out.photos = photos_map.get(i.id, [])
        result.append(out)
    return InspectionListOut(total=total, list=result)


def today_pending(db: Session, user_id: int) -> list[dict]:
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)

    inspected = db.query(Inspection.point_id).filter(
        Inspection.user_id == user_id,
        Inspection.created_at >= today_start,
        Inspection.created_at < today_end,
    ).subquery()

    points = db.query(Point).filter(
        Point.deleted_at.is_(None), Point.status == "active",
    ).all()

    pending = []
    for p in points:
        already = db.query(Inspection).filter(
            Inspection.point_id == p.id,
            Inspection.user_id == user_id,
            Inspection.created_at >= today_start,
            Inspection.created_at < today_end,
        ).first()
        if not already:
            pending.append({"id": p.id, "name": p.name, "category_id": p.category_id})
    return pending
