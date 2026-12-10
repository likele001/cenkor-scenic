import io
from datetime import date, datetime, timezone

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import ValidationException
from app.models.device import Device
from app.models.export_task import ExportTask
from app.models.hazard import Hazard
from app.models.inspection import Inspection
from app.models.point import Point
from app.models.point_category import PointCategory
from app.models.user import SysUser
from app.models.work_order import WorkOrder, WorkOrderLog, WorkOrderRepair

EXPORT_TYPES = ("inspection", "hazard", "work_order", "device")


def _header_style():
    return {
        "font": Font(bold=True, size=11),
        "fill": PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid"),
        "font_color": "FFFFFF",
        "alignment": Alignment(horizontal="center", vertical="center"),
    }


def _apply_header(ws, headers, widths=None):
    header_font = Font(bold=True, size=11, color="FFFFFF")
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
    if widths:
        for col_idx, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + col_idx) if col_idx <= 26 else "A"].width = w


def _add_meta(ws, export_type: str, user: SysUser):
    ws["A1"] = f"{settings.SCENIC_NAME or '景区'} - {export_type} - 导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    ws["A1"].font = Font(bold=True, size=14)
    ws.merge_cells("A1:F1")


def _gen_filename(export_type: str, start_date, end_date) -> str:
    scenic = (settings.SCENIC_NAME or "景区").replace("/", "_")
    date_str = ""
    if start_date or end_date:
        s = start_date or date.today()
        e = end_date or date.today()
        date_str = f"{s.strftime('%Y%m%d')}_{e.strftime('%Y%m%d')}"
    type_map = {"inspection": "巡检记录", "hazard": "隐患台账", "work_order": "工单汇总", "device": "设备维保"}
    return f"{scenic}_{type_map.get(export_type, export_type)}_{date_str or 'all'}_v1.xlsx"


def export_inspection(db: Session, params, user: SysUser) -> ExportTask:
    q = db.query(Inspection, Point, PointCategory).join(Point, Inspection.point_id == Point.id).join(
        PointCategory, Point.category_id == PointCategory.id
    )
    if params.start_date:
        q = q.filter(Inspection.created_at >= datetime.combine(params.start_date, datetime.min.time()))
    if params.end_date:
        q = q.filter(Inspection.created_at <= datetime.combine(params.end_date, datetime.max.time()))
    if params.point_category_id:
        q = q.filter(Point.category_id == params.point_category_id)

    rows = q.order_by(Inspection.created_at.desc()).limit(10000).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "巡检记录"
    headers = ["序号", "巡检时间", "点位名称", "点位分类", "巡检人", "巡检结果", "GPS有效", "备注", "照片数"]
    _apply_header(ws, headers, [6, 20, 20, 15, 12, 12, 8, 30, 8])

    for idx, (insp, point, cat) in enumerate(rows, 1):
        inspector = db.query(SysUser).filter(SysUser.id == insp.user_id).first()
        photo_count = db.query(InspectionPhoto).filter(InspectionPhoto.inspection_id == insp.id).count() if False else 0
        ws.append([
            idx, insp.created_at.strftime("%Y-%m-%d %H:%M"), point.name, cat.name,
            inspector.real_name if inspector else f"用户{insp.user_id}",
            insp.result, "是" if insp.gps_valid else "否", insp.remark or "", photo_count,
        ])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def export_hazard(db: Session, params, user: SysUser):
    q = db.query(Hazard, Point, PointCategory).join(Point, Hazard.point_id == Point.id).join(
        PointCategory, Point.category_id == PointCategory.id
    )
    if params.start_date:
        q = q.filter(Hazard.created_at >= datetime.combine(params.start_date, datetime.min.time()))
    if params.end_date:
        q = q.filter(Hazard.created_at <= datetime.combine(params.end_date, datetime.max.time()))
    if params.risk_level:
        q = q.filter(Hazard.risk_level == params.risk_level)
    if params.point_category_id:
        q = q.filter(Point.category_id == params.point_category_id)

    rows = q.order_by(Hazard.created_at.desc()).limit(10000).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "隐患整改台账"
    headers = ["序号", "隐患编号", "发现时间", "点位名称", "点位分类", "隐患分类", "风险等级", "隐患描述", "上报人", "闭环状态"]
    _apply_header(ws, headers, [6, 20, 18, 18, 14, 14, 10, 40, 12, 12])

    risk_map = {"general": "一般", "major": "较大", "critical": "重大"}
    for idx, (hazard, point, cat) in enumerate(rows, 1):
        reporter = db.query(SysUser).filter(SysUser.id == hazard.reporter_id).first()
        order = db.query(WorkOrder).filter(WorkOrder.hazard_id == hazard.id).first()
        ws.append([
            idx, hazard.code, hazard.created_at.strftime("%Y-%m-%d %H:%M"), point.name, cat.name,
            hazard.category, risk_map.get(hazard.risk_level, hazard.risk_level),
            hazard.description, reporter.real_name if reporter else f"用户{hazard.reporter_id}",
            order.status if order else "未派单",
        ])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def export_work_order(db: Session, params, user: SysUser):
    q = db.query(WorkOrder, Hazard, Point).join(Hazard, WorkOrder.hazard_id == Hazard.id).join(
        Point, Hazard.point_id == Point.id
    )
    if params.start_date:
        q = q.filter(WorkOrder.created_at >= datetime.combine(params.start_date, datetime.min.time()))
    if params.end_date:
        q = q.filter(WorkOrder.created_at <= datetime.combine(params.end_date, datetime.max.time()))
    if params.order_status:
        q = q.filter(WorkOrder.status == params.order_status)
    if params.assignee_id:
        q = q.filter(WorkOrder.assignee_ids.contains(str(params.assignee_id)))

    rows = q.order_by(WorkOrder.created_at.desc()).limit(10000).all()

    wb = Workbook()
    ws = wb.active
    ws.title = "工单闭环汇总"
    headers = ["序号", "工单编号", "隐患编号", "点位名称", "派单时间", "维修人", "完成时间", "验收时间", "状态", "是否超期"]
    _apply_header(ws, headers, [6, 20, 20, 18, 18, 12, 18, 18, 10, 8])

    for idx, (order, hazard, point) in enumerate(rows, 1):
        repair = db.query(WorkOrderRepair).filter(WorkOrderRepair.order_id == order.id).first()
        assignee_names = []
        if order.assignee_ids:
            import json
            try:
                ids = json.loads(order.assignee_ids)
                users = db.query(SysUser).filter(SysUser.id.in_(ids)).all()
                assignee_names = [u.real_name or u.username for u in users]
            except Exception:
                pass
        ws.append([
            idx, order.code, hazard.code, point.name,
            order.created_at.strftime("%Y-%m-%d %H:%M") if order.created_at else "",
            "、".join(assignee_names),
            repair.finish_at.strftime("%Y-%m-%d %H:%M") if repair and repair.finish_at else "",
            order.closed_at.strftime("%Y-%m-%d %H:%M") if order.closed_at else "",
            order.status, "是" if order.overdue_flag else "否",
        ])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def export_device(db: Session, params, user: SysUser):
    q = db.query(Device).filter(Device.deleted_at.is_(None))
    if params.start_date:
        q = q.filter(Device.created_at >= datetime.combine(params.start_date, datetime.min.time()))
    if params.end_date:
        q = q.filter(Device.created_at <= datetime.combine(params.end_date, datetime.max.time()))

    devices = q.order_by(Device.created_at.desc()).all()

    wb = Workbook()

    # Sheet 1: Device list
    ws1 = wb.active
    ws1.title = "设备清单"
    headers = ["序号", "设备名称", "类型", "编号", "型号", "安装位置", "投用日期", "年检到期日", "维保单位", "联系人", "状态"]
    _apply_header(ws1, headers, [6, 20, 12, 16, 14, 18, 12, 12, 18, 16, 8])
    status_map = {"in_use": "在用", "stopped": "停用", "scrapped": "报废"}
    for idx, d in enumerate(devices, 1):
        ws1.append([
            idx, d.name, d.type, d.code, d.model or "", d.location or "",
            d.install_date.strftime("%Y-%m-%d") if d.install_date else "",
            d.inspect_due_date.strftime("%Y-%m-%d") if d.inspect_due_date else "",
            d.maintain_vendor or "", d.contact or "", status_map.get(d.status, d.status),
        ])

    # Sheet 2: Expiring devices
    ws2 = wb.create_sheet("即将到期清单")
    today = date.today()
    expiring = [d for d in devices if d.inspect_due_date and d.status == "in_use" and (d.inspect_due_date - today).days <= 15]
    _apply_header(ws2, ["序号", "设备名称", "编号", "年检到期日", "剩余天数"], [6, 20, 16, 12, 10])
    for idx, d in enumerate(expiring, 1):
        ws2.append([idx, d.name, d.code, d.inspect_due_date.strftime("%Y-%m-%d"), (d.inspect_due_date - today).days])

    # Sheet 3: Maintenance records
    from app.models.device import DeviceRecord
    ws3 = wb.create_sheet("维保记录")
    records = db.query(DeviceRecord).order_by(DeviceRecord.record_date.desc()).limit(10000).all()
    _apply_header(ws3, ["序号", "设备名称", "日期", "类型", "内容", "执行人", "费用"], [6, 20, 12, 10, 30, 12, 10])
    type_map = {"daily": "日常保养", "annual": "年检", "repair": "维修"}
    for idx, r in enumerate(records, 1):
        dev = db.query(Device).filter(Device.id == r.device_id).first()
        ws3.append([
            idx, dev.name if dev else "", r.record_date.strftime("%Y-%m-%d") if r.record_date else "",
            type_map.get(r.type, r.type), r.content or "", r.executor or "",
            str(r.cost) if r.cost else "",
        ])

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def create_export(db: Session, params, user: SysUser) -> ExportTask:
    if params.type not in EXPORT_TYPES:
        raise ValidationException(f"Unknown export type: {params.type}")

    task = ExportTask(
        user_id=user.id,
        type=params.type,
        params_json=params.model_dump(),
        status="processing",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    try:
        buf = {
            "inspection": export_inspection,
            "hazard": export_hazard,
            "work_order": export_work_order,
            "device": export_device,
        }[params.type](db, params, user)

        import uuid
        from app.models.file_object import FileObject
        from pathlib import Path

        filename = f"{uuid.uuid4().hex}.xlsx"
        upload_dir = Path(settings.STORAGE_LOCAL_PATH) / "exports"
        upload_dir.mkdir(parents=True, exist_ok=True)
        filepath = upload_dir / filename
        filepath.write_bytes(buf.read())

        fobj = FileObject(
            biz_type="export",
            storage="local",
            path=str(filepath),
            url=f"/uploads/exports/{filename}",
            size=filepath.stat().st_size,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        db.add(fobj)
        db.commit()
        db.refresh(fobj)

        task.status = "done"
        task.file_id = str(fobj.id)
        db.commit()
        db.refresh(task)
    except Exception as e:
        task.status = "failed"
        task.params_json = {**(task.params_json or {}), "error": str(e)}
        db.commit()
        db.refresh(task)

    return task
