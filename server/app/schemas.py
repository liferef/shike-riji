from datetime import date, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

HabitTypeLiteral = Literal["checkbox", "count", "time"]


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserOut"


class UserOut(BaseModel):
    id: int
    nickname: str
    avatar_url: str
    timezone: str

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    nickname: str | None = None
    avatar_url: str | None = None
    timezone: str | None = None


class WxLoginIn(BaseModel):
    code: str
    nickname: str | None = None
    avatar_url: str | None = None


class DevLoginIn(BaseModel):
    nickname: str = "开发用户"
    openid: str | None = None


class HabitCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    habit_type: HabitTypeLiteral
    target_count: int = 1
    sort_order: int = 0
    active_days: int = 127
    circle_id: int | None = None


class HabitUpdate(BaseModel):
    name: str | None = None
    target_count: int | None = None
    sort_order: int | None = None
    active_days: int | None = None
    is_active: bool | None = None
    circle_id: int | None = None


class HabitOut(BaseModel):
    id: int
    owner_id: int
    circle_id: int | None
    name: str
    habit_type: HabitTypeLiteral
    target_count: int
    sort_order: int
    active_days: int
    is_active: bool

    model_config = {"from_attributes": True}


class LogValueIn(BaseModel):
    local_date: date | None = None
    # for checkbox: done; for count: delta or absolute count; for time: time string
    done: bool | None = None
    count: int | None = None
    delta: int | None = None
    time: str | None = None


class HabitLogOut(BaseModel):
    id: int
    habit_id: int
    user_id: int
    local_date: date
    value: dict[str, Any]
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class TodayHabitItem(BaseModel):
    habit: HabitOut
    log: HabitLogOut | None = None
    done: bool
    gap: bool


class CompanionProgress(BaseModel):
    user: UserOut
    completed: int
    total: int
    rate: float


class TodayOut(BaseModel):
    date: date
    items: list[TodayHabitItem]
    gap_count: int
    companions: list[CompanionProgress] = []


class CircleCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)


class CircleJoin(BaseModel):
    invite_code: str


class CircleMemberOut(BaseModel):
    user: UserOut
    role: str
    today_completed: int = 0
    today_total: int = 0


class CircleOut(BaseModel):
    id: int
    name: str
    invite_code: str
    members: list[CircleMemberOut] = []

    model_config = {"from_attributes": True}


class MemberDayLog(BaseModel):
    user: UserOut
    date: date
    items: list[TodayHabitItem]


class CircleWeekOut(BaseModel):
    circle_id: int
    days: list[date]
    members: list[UserOut]
    # habit_id -> user_id -> date_iso -> done/value summary
    matrix: dict[str, Any]


class NudgeIn(BaseModel):
    to_user_id: int
    message: str = "该打卡啦，互相监督！"


class NudgeOut(BaseModel):
    id: int
    delivered: bool
    message: str
    detail: str = ""


class SubscribeIn(BaseModel):
    template_id: str | None = None
    count: int = 1


class LoginCodeOut(BaseModel):
    code: str
    expires_in: int


class LoginCodeExchange(BaseModel):
    code: str


class WeeklyReportOut(BaseModel):
    week_start: date
    week_end: date
    summary: dict[str, Any]


class DailyNoteIn(BaseModel):
    local_date: date | None = None
    content: str = ""
    mood: str = ""


class DailyNoteOut(BaseModel):
    id: int
    local_date: date
    content: str
    mood: str
    updated_at: datetime | None = None

    model_config = {"from_attributes": True}


class CalendarDayOut(BaseModel):
    date: date
    habit_total: int = 0
    habit_done: int = 0
    has_note: bool = False
