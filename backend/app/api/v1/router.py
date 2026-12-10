from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.devices import router as devices_router
from app.api.v1.exports import router as exports_router
from app.api.v1.files import router as files_router
from app.api.v1.hazards import router as hazards_router
from app.api.v1.health import router as health_router
from app.api.v1.inspections import router as inspections_router
from app.api.v1.permissions import router as permissions_router
from app.api.v1.points import router as points_router
from app.api.v1.roles import router as roles_router
from app.api.v1.settings import router as settings_router
from app.api.v1.users import router as users_router
from app.api.v1.notifications import router as notifications_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health_router, tags=["health"])
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(roles_router)
api_router.include_router(permissions_router)
api_router.include_router(points_router)
api_router.include_router(files_router)
api_router.include_router(inspections_router)
api_router.include_router(hazards_router)
api_router.include_router(devices_router)
api_router.include_router(exports_router)
api_router.include_router(notifications_router)
api_router.include_router(settings_router)
