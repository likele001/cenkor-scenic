from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.point_category import PointCategory
from app.models.permission import SysPermission
from app.models.role import SysRole
from app.models.user import SysUser

BUILTIN_ROLES = [
    ("admin", "景区管理员"),
    ("safety_staff", "安全员/内勤"),
    ("inspector", "巡检员/保安"),
    ("repairer", "维修人员"),
    ("viewer", "只读/检查接待"),
]

BUILTIN_CATEGORIES = [
    "边坡护栏", "消防设施", "游船/观光车", "游乐设施",
    "卫生间", "标识标牌", "防汛点位", "森林防火",
]

PERMISSION_CODES = [
    ("user", "user:view", "查看用户", "menu"),
    ("user", "user:create", "新增用户", "api"),
    ("user", "user:update", "编辑用户", "api"),
    ("user", "user:delete", "删除用户", "api"),
    ("role", "role:view", "查看角色", "menu"),
    ("role", "role:create", "新增角色", "api"),
    ("role", "role:update", "编辑角色", "api"),
    ("role", "role:delete", "删除角色", "api"),
    ("role", "role:assign_perms", "分配权限", "api"),
    ("point", "point:view", "查看点位", "menu"),
    ("point", "point:create", "新增点位", "api"),
    ("point", "point:update", "编辑点位", "api"),
    ("point", "point:delete", "删除点位", "api"),
    ("inspection", "inspection:create", "提交巡检", "api"),
    ("inspection", "inspection:view", "查看巡检", "api"),
    ("hazard", "hazard:create", "上报隐患", "api"),
    ("hazard", "hazard:dispatch", "派单", "api"),
    ("hazard", "hazard:repair", "维修回填", "api"),
    ("hazard", "hazard:review", "复核", "api"),
    ("hazard", "hazard:cancel", "作废工单", "api"),
    ("device", "device:view", "查看设备", "menu"),
    ("device", "device:create", "新增设备", "api"),
    ("device", "device:update", "编辑设备", "api"),
    ("device", "device:delete", "删除设备", "api"),
    ("report", "report:export", "导出台账", "api"),
    ("system", "system:config", "系统设置", "menu"),
]


def seed_all():
    db: Session = SessionLocal()
    try:
        if db.query(SysUser).count() == 0:
            db.add(SysUser(
                username="admin",
                password_hash=hash_password("admin123"),
                real_name="系统管理员",
                status=1,
                is_super_admin=True,
            ))
            db.commit()
            print("Seeded admin user: admin / admin123")

        if db.query(PointCategory).count() == 0:
            for i, name in enumerate(BUILTIN_CATEGORIES):
                db.add(PointCategory(name=name, sort=i, is_builtin=True))
            db.commit()
            print(f"Seeded {len(BUILTIN_CATEGORIES)} builtin categories")

        if db.query(SysRole).count() == 0:
            from app.models.user_role import sys_user_role, sys_role_permission
            for code, name in BUILTIN_ROLES:
                db.add(SysRole(code=code, name=name, is_builtin=True))
            db.commit()
            admin_role = db.query(SysRole).filter(SysRole.code == "admin").first()
            admin_user = db.query(SysUser).filter(SysUser.username == "admin").first()
            if admin_role and admin_user:
                db.execute(sys_user_role.insert().values(user_id=admin_user.id, role_id=admin_role.id))
                all_perms = db.query(SysPermission).all()
                for p in all_perms:
                    db.execute(sys_role_permission.insert().values(role_id=admin_role.id, permission_id=p.id))
                db.commit()
            print(f"Seeded {len(BUILTIN_ROLES)} builtin roles")

        if db.query(SysPermission).count() == 0:
            for module, code, name, ptype in PERMISSION_CODES:
                db.add(SysPermission(code=code, name=name, module=module, type=ptype))
            db.commit()
            print(f"Seeded {len(PERMISSION_CODES)} permissions")
    finally:
        db.close()


if __name__ == "__main__":
    seed_all()
