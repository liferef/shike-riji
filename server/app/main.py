import logging
from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.routers import auth, circles, habits, logs, notes, reports, today
from app.services.reminders import run_daily_reminders

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
settings = get_settings()
scheduler = AsyncIOScheduler(timezone=settings.timezone)


async def _reminder_job() -> None:
    async with SessionLocal() as db:
        sent = await run_daily_reminders(db)
        logger.info("Daily reminder job sent=%s", sent)


@asynccontextmanager
async def lifespan(_: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    scheduler.add_job(
        _reminder_job,
        "cron",
        hour=settings.reminder_hour,
        minute=settings.reminder_minute,
        id="daily_reminder",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("API started; reminder at %s:%s", settings.reminder_hour, settings.reminder_minute)
    yield
    scheduler.shutdown(wait=False)
    await engine.dispose()


app = FastAPI(title=settings.app_name, lifespan=lifespan)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(habits.router, prefix="/api")
app.include_router(logs.router, prefix="/api")
app.include_router(today.router, prefix="/api")
app.include_router(circles.router, prefix="/api")
app.include_router(reports.router, prefix="/api")
app.include_router(notes.router, prefix="/api")


@app.get("/api/health")
async def health():
    return {"ok": True, "app": settings.app_name}
