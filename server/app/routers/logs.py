from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import CircleMember, Habit, HabitLog, HabitType, User
from app.schemas import HabitLogOut, LogValueIn
from app.utils import today_in_tz

router = APIRouter(prefix="/logs", tags=["logs"])


async def _can_log(db: AsyncSession, user: User, habit: Habit) -> bool:
    if habit.owner_id == user.id and habit.circle_id is None:
        return True
    if habit.circle_id is None:
        return habit.owner_id == user.id
    result = await db.execute(
        select(CircleMember).where(
            CircleMember.circle_id == habit.circle_id, CircleMember.user_id == user.id
        )
    )
    return result.scalar_one_or_none() is not None


@router.post("/{habit_id}", response_model=HabitLogOut)
async def upsert_log(
    habit_id: int,
    body: LogValueIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Habit).where(Habit.id == habit_id, Habit.is_active.is_(True)))
    habit = result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="习惯不存在")
    if not await _can_log(db, user, habit):
        raise HTTPException(status_code=403, detail="无权打卡该习惯")

    local_date = body.local_date or today_in_tz(user.timezone)
    existing = await db.execute(
        select(HabitLog).where(
            HabitLog.user_id == user.id,
            HabitLog.habit_id == habit_id,
            HabitLog.local_date == local_date,
        )
    )
    log = existing.scalar_one_or_none()
    value = dict(log.value) if log else {}

    if habit.habit_type == HabitType.checkbox:
        if body.done is None:
            value["done"] = not bool(value.get("done"))
        else:
            value["done"] = body.done
    elif habit.habit_type == HabitType.count:
        current = int(value.get("count", 0))
        if body.count is not None:
            current = max(0, body.count)
        elif body.delta is not None:
            current = max(0, current + body.delta)
        else:
            current = current + 1
        value["count"] = current
    elif habit.habit_type == HabitType.time:
        if body.time:
            value["time"] = body.time
        else:
            now = datetime.now(ZoneInfo(user.timezone))
            value["time"] = now.strftime("%H:%M")

    if log:
        log.value = value
    else:
        log = HabitLog(user_id=user.id, habit_id=habit_id, local_date=local_date, value=value)
        db.add(log)
    await db.commit()
    await db.refresh(log)
    return HabitLogOut.model_validate(log)
