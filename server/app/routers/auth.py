import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import create_access_token, get_or_create_user
from app.config import get_settings
from app.database import get_db
from app.deps import get_current_user
from app.models import LoginCode, User
from app.schemas import (
    DevLoginIn,
    LoginCodeExchange,
    LoginCodeOut,
    TokenOut,
    UserOut,
    UserUpdate,
    WxLoginIn,
)
from app.wechat import code2session

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()


def _token_response(user: User) -> TokenOut:
    return TokenOut(access_token=create_access_token(user.id), user=UserOut.model_validate(user))


@router.post("/wx-login", response_model=TokenOut)
async def wx_login(body: WxLoginIn, db: AsyncSession = Depends(get_db)):
    try:
        session = await code2session(body.code)
    except RuntimeError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    user = await get_or_create_user(
        db,
        openid=session["openid"],
        nickname=body.nickname,
        avatar_url=body.avatar_url,
    )
    return _token_response(user)


@router.post("/dev-login", response_model=TokenOut)
async def dev_login(body: DevLoginIn, db: AsyncSession = Depends(get_db)):
    if not settings.allow_dev_login:
        raise HTTPException(status_code=403, detail="开发登录已关闭")
    openid = body.openid or f"dev_{body.nickname}"
    user = await get_or_create_user(db, openid=openid, nickname=body.nickname)
    return _token_response(user)


@router.get("/me", response_model=UserOut)
async def me(user: User = Depends(get_current_user)):
    return UserOut.model_validate(user)


@router.patch("/me", response_model=UserOut)
async def update_me(
    body: UserUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.nickname is not None:
        user.nickname = body.nickname
    if body.avatar_url is not None:
        user.avatar_url = body.avatar_url
    if body.timezone is not None:
        user.timezone = body.timezone
    await db.commit()
    await db.refresh(user)
    return UserOut.model_validate(user)


@router.post("/login-code", response_model=LoginCodeOut)
async def create_login_code(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    code = secrets.token_hex(3).upper()
    expires = datetime.now(timezone.utc) + timedelta(minutes=10)
    db.add(LoginCode(user_id=user.id, code=code, expires_at=expires))
    await db.commit()
    return LoginCodeOut(code=code, expires_in=600)


@router.post("/login-code/exchange", response_model=TokenOut)
async def exchange_login_code(body: LoginCodeExchange, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(LoginCode).where(LoginCode.code == body.code.upper()))
    row = result.scalar_one_or_none()
    now = datetime.now(timezone.utc)
    if not row or row.used:
        raise HTTPException(status_code=400, detail="登录码无效")
    expires = row.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < now:
        raise HTTPException(status_code=400, detail="登录码已过期")
    row.used = True
    user_result = await db.execute(select(User).where(User.id == row.user_id))
    user = user_result.scalar_one()
    await db.commit()
    return _token_response(user)
