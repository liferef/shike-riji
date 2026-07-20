from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from app.models import Habit, HabitLog, HabitType


def today_in_tz(tz_name: str = "Asia/Shanghai") -> date:
    return datetime.now(ZoneInfo(tz_name)).date()


def weekday_bit(d: date) -> int:
    # Monday=0 .. Sunday=6 -> bits 1,2,4,8,16,32,64
    return 1 << d.weekday()


def habit_active_on(habit: Habit, d: date) -> bool:
    return bool(habit.active_days & weekday_bit(d))


def is_log_done(habit: Habit, log: HabitLog | None) -> bool:
    if log is None:
        return False
    value = log.value or {}
    if habit.habit_type == HabitType.checkbox:
        return bool(value.get("done"))
    if habit.habit_type == HabitType.count:
        return int(value.get("count", 0)) >= habit.target_count
    if habit.habit_type == HabitType.time:
        return bool(value.get("time"))
    return False


def week_range(d: date) -> tuple[date, date]:
    """Monday-Sunday containing d."""
    start = d - timedelta(days=d.weekday())
    end = start + timedelta(days=6)
    return start, end


def previous_week_range(d: date) -> tuple[date, date]:
    start, _ = week_range(d)
    prev_end = start - timedelta(days=1)
    return week_range(prev_end)
