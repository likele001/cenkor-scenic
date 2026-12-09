from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.security import create_access_token
from app.models.user import SysUser
from app.schemas.user import UserCreate, UserOut
from app.services.user_service import authenticate, create_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login(username: str, password: str, db: Session = Depends(get_db)):
    user = authenticate(db, username, password)
    token = create_access_token({"sub": str(user.id), "username": user.username})
    return {"code": 0, "msg": "ok", "data": {"token": token, "user": UserOut.model_validate(user).model_dump()}}


@router.post("/register")
async def register(data: UserCreate, db: Session = Depends(get_db)):
    user = create_user(db, data)
    token = create_access_token({"sub": str(user.id), "username": user.username})
    return {"code": 0, "msg": "ok", "data": {"token": token, "user": UserOut.model_validate(user).model_dump()}}


@router.get("/me")
async def me(user: SysUser = Depends(get_current_user)):
    return {"code": 0, "msg": "ok", "data": UserOut.model_validate(user).model_dump()}
