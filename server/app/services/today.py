from datetime import date

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import CircleMember, Habit, HabitLog, User
from app.schemas import CompanionProgress, HabitLogOut, HabitOut, TodayHabitItem, TodayOut, UserOut
from app.utils import habit_active_on, is_log_done, today_in_tz


async def visible_habits_for_user(db: AsyncSession, user: User) -> list[Habit]:
    """Personal habits owned by user + circle habits from circles they belong to."""
    memberships = await db.execute(select(CircleMember.circle_id).where(CircleMember.user_id == user.id))
    circle_ids = list(memberships.scalars().all())

    conditions = [and_(Habit.owner_id == user.id, Habit.circle_id.is_(None))]
    if circle_ids:
        conditions.append(Habit.circle_id.in_(circle_ids))

    result = await db.execute(
        select(Habit)
        .where(Habit.is_active.is_(True), or_(*conditions))
        .order_by(Habit.sort_order, Habit.id)
    )
    return list(result.scalars().all())


async def logs_for_user_date(
    db: AsyncSession, user_id: int, habit_ids: list[int], d: date
) -> dict[int, HabitLog]:
    if not habit_ids:
        return {}
    result = await db.execute(
        select(HabitLog).where(
            HabitLog.user_id == user_id,
            HabitLog.local_date == d,
            HabitLog.habit_id.in_(habit_ids),
        )
    )
    return {log.habit_id: log for log in result.scalars().all()}


async def build_today(db: AsyncSession, user: User, d: date | None = None) -> TodayOut:
    d = d or today_in_tz(user.timezone)
    habits = await visible_habits_for_user(db, user)
    active = [h for h in habits if habit_active_on(h, d)]
    logs = await logs_for_user_date(db, user.id, [h.id for h in active], d)

    items: list[TodayHabitItem] = []
    gap_count = 0
    for habit in active:
        log = logs.get(habit.id)
        done = is_log_done(habit, log)
        gap = not done
        if gap:
            gap_count += 1
        items.append(
            TodayHabitItem(
                habit=HabitOut.model_validate(habit),
                log=HabitLogOut.model_validate(log) if log else None,
                done=done,
                gap=gap,
            )
        )

    items.sort(key=lambda x: (0 if x.gap else 1, x.habit.sort_order, x.habit.id))
    companions = await companion_progress(db, user, d)
    return TodayOut(date=d, items=items, gap_count=gap_count, companions=companions)


async def companion_progress(db: AsyncSession, user: User, d: date) -> list[CompanionProgress]:
    circle_ids_result = await db.execute(
        select(CircleMember.circle_id).where(CircleMember.user_id == user.id)
    )
    circle_ids = list(circle_ids_result.scalars().all())
    if not circle_ids:
        return []

    peers_result = await db.execute(
        select(CircleMember)
        .options(selectinload(CircleMember.user))
        .where(CircleMember.circle_id.in_(circle_ids), CircleMember.user_id != user.id)
    )

    seen: set[int] = set()
    out: list[CompanionProgress] = []

    for member in peers_result.scalars().all():
        if member.user_id in seen:
            continue
        seen.add(member.user_id)
        peer = member.user
        peer_habits = await visible_habits_for_user(db, peer)
        peer_active = [h for h in peer_habits if habit_active_on(h, d)]
        logs = await logs_for_user_date(db, peer.id, [h.id for h in peer_active], d)
        completed = sum(1 for h in peer_active if is_log_done(h, logs.get(h.id)))
        total = len(peer_active)
        rate = (completed / total) if total else 0.0
        out.append(
            CompanionProgress(
                user=UserOut.model_validate(peer),
                completed=completed,
                total=total,
                rate=round(rate, 2),
            )
        )
    return out
