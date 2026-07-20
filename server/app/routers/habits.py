from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import CircleMember, Habit, HabitType, User
from app.schemas import HabitCreate, HabitOut, HabitUpdate

router = APIRouter(prefix="/habits", tags=["habits"])


async def _ensure_circle_member(db: AsyncSession, user_id: int, circle_id: int) -> None:
    result = await db.execute(
        select(CircleMember).where(
            CircleMember.circle_id == circle_id, CircleMember.user_id == user_id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=403, detail="不在该圈子中")


@router.get("", response_model=list[HabitOut])
async def list_habits(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    from app.services.today import visible_habits_for_user

    habits = await visible_habits_for_user(db, user)
    # also include inactive owned habits for manage page
    owned = await db.execute(
        select(Habit).where(Habit.owner_id == user.id).order_by(Habit.sort_order, Habit.id)
    )
    by_id = {h.id: h for h in habits}
    for h in owned.scalars().all():
        by_id[h.id] = h
    return [HabitOut.model_validate(h) for h in sorted(by_id.values(), key=lambda x: (x.sort_order, x.id))]


@router.post("", response_model=HabitOut)
async def create_habit(
    body: HabitCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if body.circle_id is not None:
        await _ensure_circle_member(db, user.id, body.circle_id)
    habit = Habit(
        owner_id=user.id,
        circle_id=body.circle_id,
        name=body.name,
        habit_type=HabitType(body.habit_type),
        target_count=body.target_count,
        sort_order=body.sort_order,
        active_days=body.active_days,
    )
    db.add(habit)
    await db.commit()
    await db.refresh(habit)
    return HabitOut.model_validate(habit)


@router.patch("/{habit_id}", response_model=HabitOut)
async def update_habit(
    habit_id: int,
    body: HabitUpdate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Habit).where(Habit.id == habit_id))
    habit = result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="习惯不存在")
    if habit.owner_id != user.id:
        raise HTTPException(status_code=403, detail="只能编辑自己创建的习惯")
    data = body.model_dump(exclude_unset=True)
    if "circle_id" in data and data["circle_id"] is not None:
        await _ensure_circle_member(db, user.id, data["circle_id"])
    for key, value in data.items():
        setattr(habit, key, value)
    await db.commit()
    await db.refresh(habit)
    return HabitOut.model_validate(habit)


@router.post("/cleanup-duplicates")
async def cleanup_duplicates(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate duplicate personal habits with the same name, keep the oldest."""
    result = await db.execute(
        select(Habit)
        .where(
            Habit.owner_id == user.id,
            Habit.circle_id.is_(None),
            Habit.is_active.is_(True),
        )
        .order_by(Habit.id)
    )
    seen: set[str] = set()
    removed = 0
    for habit in result.scalars().all():
        key = habit.name.strip()
        if key in seen:
            habit.is_active = False
            removed += 1
        else:
            seen.add(key)
    await db.commit()
    return {"ok": True, "removed": removed}


@router.delete("/{habit_id}")
async def delete_habit(
    habit_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Habit).where(Habit.id == habit_id))
    habit = result.scalar_one_or_none()
    if not habit:
        raise HTTPException(status_code=404, detail="习惯不存在")
    if habit.owner_id != user.id:
        raise HTTPException(status_code=403, detail="只能删除自己创建的习惯")
    habit.is_active = False
    await db.commit()
    return {"ok": True}
