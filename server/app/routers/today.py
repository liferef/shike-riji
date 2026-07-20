from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import User
from app.schemas import TodayOut
from app.services.today import build_today

router = APIRouter(prefix="/today", tags=["today"])


@router.get("", response_model=TodayOut)
async def get_today(
    day: date | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await build_today(db, user, d=day)
