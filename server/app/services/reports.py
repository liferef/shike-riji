from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import HabitType, User, WeeklyReport
from app.schemas import WeeklyReportOut
from app.services.today import logs_for_user_date, visible_habits_for_user
from app.utils import habit_active_on, is_log_done, previous_week_range, today_in_tz, week_range


async def generate_weekly_report(
    db: AsyncSession, user: User, week_start: date | None = None, persist: bool = True
) -> WeeklyReportOut:
    if week_start is None:
        week_start, week_end = previous_week_range(today_in_tz(user.timezone))
    else:
        week_start, week_end = week_range(week_start)

    habits = await visible_habits_for_user(db, user)
    days = [week_start + timedelta(days=i) for i in range(7)]

    total_slots = 0
    completed_slots = 0
    count_habit_stats: dict[int, dict] = {}
    time_habit_stats: dict[int, list[str]] = {}
    per_habit: list[dict] = []

    for habit in habits:
        habit_days = 0
        habit_done = 0
        for d in days:
            if not habit_active_on(habit, d):
                continue
            habit_days += 1
            total_slots += 1
            logs = await logs_for_user_date(db, user.id, [habit.id], d)
            log = logs.get(habit.id)
            done = is_log_done(habit, log)
            if done:
                habit_done += 1
                completed_slots += 1
            if habit.habit_type == HabitType.count and log:
                stats = count_habit_stats.setdefault(
                    habit.id, {"name": habit.name, "target": habit.target_count, "met_days": 0, "total_days": 0}
                )
                stats["total_days"] += 1
                if int((log.value or {}).get("count", 0)) >= habit.target_count:
                    stats["met_days"] += 1
            if habit.habit_type == HabitType.time and log and (log.value or {}).get("time"):
                time_habit_stats.setdefault(habit.id, [])
                time_habit_stats[habit.id].append((log.value or {})["time"])
                # attach name once via per_habit later

        rate = (habit_done / habit_days) if habit_days else None
        entry: dict = {
            "habit_id": habit.id,
            "name": habit.name,
            "type": habit.habit_type.value,
            "active_days": habit_days,
            "completed_days": habit_done,
            "rate": round(rate, 2) if rate is not None else None,
        }
        if habit.habit_type == HabitType.count and habit.id in count_habit_stats:
            entry["count_met_days"] = count_habit_stats[habit.id]["met_days"]
        if habit.habit_type == HabitType.time and habit.id in time_habit_stats:
            times = time_habit_stats[habit.id]
            entry["latest_times"] = times
            entry["latest_time"] = max(times) if times else None
        per_habit.append(entry)

    # longest consecutive completion across all habits (any day with gap_count==0)
    streak = 0
    best_streak = 0
    for d in days:
        day_habits = [h for h in habits if habit_active_on(h, d)]
        if not day_habits:
            continue
        logs = await logs_for_user_date(db, user.id, [h.id for h in day_habits], d)
        if all(is_log_done(h, logs.get(h.id)) for h in day_habits):
            streak += 1
            best_streak = max(best_streak, streak)
        else:
            streak = 0

    late_sleep = None
    for entry in per_habit:
        if entry["type"] == "time" and "睡" in entry["name"] and entry.get("latest_time"):
            late_sleep = {"habit": entry["name"], "latest_time": entry["latest_time"]}

    summary = {
        "completion_rate": round(completed_slots / total_slots, 2) if total_slots else 1.0,
        "completed_slots": completed_slots,
        "total_slots": total_slots,
        "best_full_day_streak": best_streak,
        "habits": per_habit,
        "count_highlights": list(count_habit_stats.values()),
        "late_sleep": late_sleep,
        "headline": _headline(completed_slots, total_slots, best_streak),
    }

    if persist:
        existing = await db.execute(
            select(WeeklyReport).where(
                WeeklyReport.user_id == user.id, WeeklyReport.week_start == week_start
            )
        )
        report = existing.scalar_one_or_none()
        if report:
            report.week_end = week_end
            report.summary = summary
        else:
            report = WeeklyReport(
                user_id=user.id,
                week_start=week_start,
                week_end=week_end,
                summary=summary,
            )
            db.add(report)
        await db.commit()

    return WeeklyReportOut(week_start=week_start, week_end=week_end, summary=summary)


def _headline(completed: int, total: int, streak: int) -> str:
    if total == 0:
        return "本周还没有活跃习惯，去「我的」里加几项吧。"
    rate = completed / total
    if rate >= 0.9:
        return f"很棒！本周完成率 {rate:.0%}，最长全勤 {streak} 天。"
    if rate >= 0.6:
        return f"本周完成率 {rate:.0%}，再稳一点就能冲到九成。"
    return f"本周完成率 {rate:.0%}，下周从最容易的 1～2 项重新起步即可。"


async def get_or_build_report(
    db: AsyncSession, user: User, which: str = "last"
) -> WeeklyReportOut:
    today = today_in_tz(user.timezone)
    if which == "current":
        start, _ = week_range(today)
        return await generate_weekly_report(db, user, week_start=start, persist=True)

    start, _ = previous_week_range(today)
    existing = await db.execute(
        select(WeeklyReport).where(WeeklyReport.user_id == user.id, WeeklyReport.week_start == start)
    )
    report = existing.scalar_one_or_none()
    if report:
        return WeeklyReportOut(
            week_start=report.week_start, week_end=report.week_end, summary=report.summary
        )
    return await generate_weekly_report(db, user, week_start=start, persist=True)
