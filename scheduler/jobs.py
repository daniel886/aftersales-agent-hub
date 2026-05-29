"""APScheduler async wrapper."""
from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from config import logger, settings

_scheduler: AsyncIOScheduler | None = None


def get_scheduler() -> AsyncIOScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = AsyncIOScheduler(timezone=settings.TIMEZONE)
    return _scheduler


def start() -> None:
    s = get_scheduler()
    if not s.running:
        s.start()
        logger.info("APScheduler started ({} timezone)", settings.TIMEZONE)


def shutdown() -> None:
    global _scheduler
    if _scheduler and _scheduler.running:
        _scheduler.shutdown(wait=False)
        logger.info("APScheduler shut down")
    _scheduler = None
