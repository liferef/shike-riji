import secrets
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.config import get_settings
from app.database import get_db
from app.deps import get_current_user
from app.models import Circle, CircleMember, Habit, MemberRole, Nudge, SubscriptionCredit, User
from app.schemas import (
    CircleCreate,
    CircleJoin,
    CircleMemberOut,
    CircleOut,
    CircleWeekOut,
    HabitOut,
    NudgeIn,
    NudgeOut,
    SubscribeIn,
    UserOut,
)
from app.services.reminders import add_subscription_credit
from app.services.today import build_today, logs_for_user_date
from app.utils import habit_active_on, is_log_done, today_in_tz
from app.wechat import send_subscribe_message

router = APIRouter(prefix="/circles", tags=["circles"])
settings = get_settings()


def _invite_code() -> str:
    return secrets.token_hex(3).upper()


async def _require_member(db: AsyncSession, circle_id: int, user_id: int) -> None:
    result = await db.execute(
        select(CircleMember).where(
            CircleMember.circle_id == circle_id, CircleMember.user_id == user_id
        )
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=403, detail="不在该圈子中")


async def _circle_out(db: AsyncSession, circle: Circle, viewer: User) -> CircleOut:
    members_result = await db.execute(
        select(CircleMember)
        .options(selectinload(CircleMember.user))
        .where(CircleMember.circle_id == circle.id)
    )
    members = list(members_result.scalars().all())
    d = today_in_tz(viewer.timezone)
    fixed: list[CircleMemberOut] = []
    for m in members:
        today = await build_today(db, m.user, d=d)
        completed = sum(1 for i in today.items if i.done)
        fixed.append(
            CircleMemberOut(
                user=UserOut.model_validate(m.user),
                role=m.role.value,
                today_completed=completed,
                today_total=len(today.items),
            )
        )
    return CircleOut(
        id=circle.id,
        name=circle.name,
        invite_code=circle.invite_code,
        members=fixed,
    )


@router.get("", response_model=list[CircleOut])
async def list_circles(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Circle)
        .join(CircleMember, CircleMember.circle_id == Circle.id)
        .where(CircleMember.user_id == user.id)
    )
    circles = list(result.scalars().unique().all())
    return [await _circle_out(db, c, user) for c in circles]


@router.post("", response_model=CircleOut)
async def create_circle(
    body: CircleCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    circle = Circle(name=body.name, invite_code=_invite_code(), created_by=user.id)
    db.add(circle)
    await db.flush()
    db.add(CircleMember(circle_id=circle.id, user_id=user.id, role=MemberRole.owner))
    await db.commit()
    await db.refresh(circle)
    return await _circle_out(db, circle, user)


@router.post("/join", response_model=CircleOut)
async def join_circle(
    body: CircleJoin,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Circle).where(Circle.invite_code == body.invite_code.strip().upper())
    )
    circle = result.scalar_one_or_none()
    if not circle:
        raise HTTPException(status_code=404, detail="邀请码无效")
    existing = await db.execute(
        select(CircleMember).where(
            CircleMember.circle_id == circle.id, CircleMember.user_id == user.id
        )
    )
    if not existing.scalar_one_or_none():
        db.add(CircleMember(circle_id=circle.id, user_id=user.id, role=MemberRole.member))
        await db.commit()
    return await _circle_out(db, circle, user)


@router.post("/subscribe")
async def subscribe(
    body: SubscribeIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    template_id = body.template_id or settings.subscribe_template_id or "default"
    credit = await add_subscription_credit(db, user, template_id, body.count)
    return {"template_id": credit.template_id, "remaining": credit.remaining}


@router.get("/{circle_id}", response_model=CircleOut)
async def get_circle(
    circle_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _require_member(db, circle_id, user.id)
    result = await db.execute(select(Circle).where(Circle.id == circle_id))
    circle = result.scalar_one_or_none()
    if not circle:
        raise HTTPException(status_code=404, detail="圈子不存在")
    return await _circle_out(db, circle, user)


@router.get("/{circle_id}/week", response_model=CircleWeekOut)
async def circle_week(
    circle_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _require_member(db, circle_id, user.id)
    d = today_in_tz(user.timezone)
    days = [d - timedelta(days=i) for i in range(6, -1, -1)]

    members_result = await db.execute(
        select(CircleMember)
        .options(selectinload(CircleMember.user))
        .where(CircleMember.circle_id == circle_id)
    )
    members = [m.user for m in members_result.scalars().all()]
    habits_result = await db.execute(
        select(Habit).where(Habit.circle_id == circle_id, Habit.is_active.is_(True))
    )
    habits = list(habits_result.scalars().all())

    matrix: dict = {}
    for habit in habits:
        matrix[str(habit.id)] = {
            "habit": HabitOut.model_validate(habit).model_dump(),
            "users": {},
        }
        for member in members:
            matrix[str(habit.id)]["users"][str(member.id)] = {}
            for day in days:
                if not habit_active_on(habit, day):
                    continue
                logs = await logs_for_user_date(db, member.id, [habit.id], day)
                log = logs.get(habit.id)
                matrix[str(habit.id)]["users"][str(member.id)][day.isoformat()] = {
                    "done": is_log_done(habit, log),
                    "value": (log.value if log else {}),
                }

    return CircleWeekOut(
        circle_id=circle_id,
        days=days,
        members=[UserOut.model_validate(m) for m in members],
        matrix=matrix,
    )


@router.get("/{circle_id}/member/{member_id}/today")
async def member_today(
    circle_id: int,
    member_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _require_member(db, circle_id, user.id)
    await _require_member(db, circle_id, member_id)
    result = await db.execute(select(User).where(User.id == member_id))
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="成员不存在")
    return await build_today(db, member)


@router.post("/{circle_id}/nudge", response_model=NudgeOut)
async def nudge(
    circle_id: int,
    body: NudgeIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await _require_member(db, circle_id, user.id)
    await _require_member(db, circle_id, body.to_user_id)
    if body.to_user_id == user.id:
        raise HTTPException(status_code=400, detail="不能催自己")

    target = await db.execute(select(User).where(User.id == body.to_user_id))
    peer = target.scalar_one()
    record = Nudge(
        circle_id=circle_id,
        from_user_id=user.id,
        to_user_id=body.to_user_id,
        message=body.message,
    )
    db.add(record)

    delivered = False
    detail = "已记录催一下；对方打开小程序即可看到进度对比"
    template_id = settings.subscribe_template_id
    if template_id:
        credit_result = await db.execute(
            select(SubscriptionCredit).where(
                SubscriptionCredit.user_id == peer.id,
                SubscriptionCredit.template_id == template_id,
                SubscriptionCredit.remaining > 0,
            )
        )
        credit = credit_result.scalar_one_or_none()
        if credit:
            ok = await send_subscribe_message(
                openid=peer.openid,
                template_id=template_id,
                page="pages/today/index",
                data={
                    "thing1": {"value": f"{user.nickname}催你打卡"},
                    "thing2": {"value": body.message[:20]},
                    "thing3": {"value": "打开看看今日缺口"},
                },
            )
            if ok:
                credit.remaining -= 1
                delivered = True
                detail = "已通过订阅消息提醒对方"
            else:
                detail = "订阅消息发送失败，已留下站内催促记录"
        else:
            detail = "对方暂无订阅额度，已留下站内催促记录"

    record.delivered = delivered
    await db.commit()
    await db.refresh(record)
    return NudgeOut(id=record.id, delivered=delivered, message=body.message, detail=detail)
