from calendar import monthrange
from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.deps import get_current_user
from app.models import DailyNote, User
from app.schemas import CalendarDayOut, DailyNoteIn, DailyNoteOut
from app.services.today import build_today
from app.utils import today_in_tz

router = APIRouter(prefix="/notes", tags=["notes"])


@router.get("", response_model=DailyNoteOut | None)
async def get_note(
    day: date | None = Query(default=None),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    d = day or today_in_tz(user.timezone)
    result = await db.execute(
        select(DailyNote).where(DailyNote.user_id == user.id, DailyNote.local_date == d)
    )
    note = result.scalar_one_or_none()
    return DailyNoteOut.model_validate(note) if note else None


@router.put("", response_model=DailyNoteOut)
async def upsert_note(
    body: DailyNoteIn,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    d = body.local_date or today_in_tz(user.timezone)
    result = await db.execute(
        select(DailyNote).where(DailyNote.user_id == user.id, DailyNote.local_date == d)
    )
    note = result.scalar_one_or_none()
    if note:
        note.content = body.content
        note.mood = body.mood or ""
    else:
        note = DailyNote(
            user_id=user.id,
            local_date=d,
            content=body.content,
            mood=body.mood or "",
        )
        db.add(note)
    await db.commit()
    await db.refresh(note)
    return DailyNoteOut.model_validate(note)


@router.get("/calendar", response_model=list[CalendarDayOut])
async def calendar_month(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    _, last = monthrange(year, month)
    start = date(year, month, 1)
    end = date(year, month, last)

    notes_result = await db.execute(
        select(DailyNote.local_date).where(
            DailyNote.user_id == user.id,
            DailyNote.local_date >= start,
            DailyNote.local_date <= end,
            DailyNote.content != "",
        )
    )
    note_days = set(notes_result.scalars().all())

    out: list[CalendarDayOut] = []
    d = start
    while d <= end:
        today_data = await build_today(db, user, d=d)
        out.append(
            CalendarDayOut(
                date=d,
                habit_total=len(today_data.items),
                habit_done=sum(1 for i in today_data.items if i.done),
                has_note=d in note_days,
            )
        )
        d += timedelta(days=1)
    return out
