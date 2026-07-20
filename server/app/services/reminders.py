import logging

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import get_settings
from app.models import SubscriptionCredit, User
from app.services.today import build_today
from app.wechat import send_subscribe_message

logger = logging.getLogger(__name__)
settings = get_settings()


async def run_daily_reminders(db: AsyncSession) -> int:
    """Send gap reminders to users with subscription credits."""
    template_id = settings.subscribe_template_id
    if not template_id:
        logger.info("No subscribe_template_id configured; skip reminders")
        return 0

    result = await db.execute(select(User))
    users = list(result.scalars().all())
    sent = 0
    for user in users:
        today = await build_today(db, user)
        if today.gap_count <= 0:
            continue
        credit_result = await db.execute(
            select(SubscriptionCredit).where(
                SubscriptionCredit.user_id == user.id,
                SubscriptionCredit.template_id == template_id,
                SubscriptionCredit.remaining > 0,
            )
        )
        credit = credit_result.scalar_one_or_none()
        if not credit:
            continue
        ok = await send_subscribe_message(
            openid=user.openid,
            template_id=template_id,
            page="pages/today/index",
            data={
                "thing1": {"value": "今日习惯提醒"},
                "thing2": {"value": f"还有{today.gap_count}项未完成"},
                "thing3": {"value": "打开小程序一键补打卡"},
            },
        )
        if ok:
            credit.remaining -= 1
            sent += 1
    await db.commit()
    return sent


async def add_subscription_credit(
    db: AsyncSession, user: User, template_id: str, count: int = 1
) -> SubscriptionCredit:
    result = await db.execute(
        select(SubscriptionCredit).where(
            SubscriptionCredit.user_id == user.id,
            SubscriptionCredit.template_id == template_id,
        )
    )
    credit = result.scalar_one_or_none()
    if credit:
        credit.remaining += count
    else:
        credit = SubscriptionCredit(user_id=user.id, template_id=template_id, remaining=count)
        db.add(credit)
    await db.commit()
    await db.refresh(credit)
    return credit
