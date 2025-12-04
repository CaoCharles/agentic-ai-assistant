"""APScheduler configuration and management."""
import logging
from datetime import datetime
from typing import Any, Callable

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.date import DateTrigger
from apscheduler.triggers.interval import IntervalTrigger

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# Global scheduler instance
_scheduler: AsyncIOScheduler | None = None


def init_scheduler() -> AsyncIOScheduler:
    """Initialize and start the scheduler."""
    global _scheduler

    if _scheduler is not None:
        return _scheduler

    _scheduler = AsyncIOScheduler(timezone=settings.scheduler_timezone)
    _scheduler.start()
    logger.info(f"Scheduler started with timezone: {settings.scheduler_timezone}")

    return _scheduler


def shutdown_scheduler() -> None:
    """Shutdown the scheduler."""
    global _scheduler

    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        logger.info("Scheduler shutdown")


def get_scheduler() -> AsyncIOScheduler | None:
    """Get the scheduler instance."""
    return _scheduler


def add_job(
    job_id: str,
    func: Callable,
    schedule_type: str,
    schedule_config: dict[str, Any],
    **kwargs,
) -> bool:
    """Add a job to the scheduler.

    Args:
        job_id: Unique job identifier
        func: Async function to execute
        schedule_type: Type of schedule (cron, interval, date)
        schedule_config: Configuration for the schedule
        **kwargs: Additional arguments passed to the job function

    Returns:
        True if job was added successfully
    """
    if not _scheduler:
        logger.error("Scheduler not initialized")
        return False

    try:
        # Create trigger based on schedule type
        if schedule_type == "cron":
            trigger = CronTrigger(**schedule_config)
        elif schedule_type == "interval":
            trigger = IntervalTrigger(**schedule_config)
        elif schedule_type == "date":
            run_date = schedule_config.get("run_date")
            if isinstance(run_date, str):
                run_date = datetime.fromisoformat(run_date)
            trigger = DateTrigger(run_date=run_date)
        else:
            logger.error(f"Unknown schedule type: {schedule_type}")
            return False

        _scheduler.add_job(
            func,
            trigger=trigger,
            id=job_id,
            replace_existing=True,
            kwargs=kwargs,
        )

        logger.info(f"Added job: {job_id} with {schedule_type} trigger")
        return True

    except Exception as e:
        logger.error(f"Failed to add job {job_id}: {e}")
        return False


def remove_job(job_id: str) -> bool:
    """Remove a job from the scheduler."""
    if not _scheduler:
        return False

    try:
        _scheduler.remove_job(job_id)
        logger.info(f"Removed job: {job_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to remove job {job_id}: {e}")
        return False


def get_jobs() -> list[dict[str, Any]]:
    """Get all scheduled jobs."""
    if not _scheduler:
        return []

    jobs = []
    for job in _scheduler.get_jobs():
        next_run = job.next_run_time
        jobs.append({
            "id": job.id,
            "name": job.name or job.id,
            "next_run": next_run.isoformat() if next_run else None,
            "trigger": str(job.trigger),
        })

    return jobs


def pause_job(job_id: str) -> bool:
    """Pause a job."""
    if not _scheduler:
        return False

    try:
        _scheduler.pause_job(job_id)
        logger.info(f"Paused job: {job_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to pause job {job_id}: {e}")
        return False


def resume_job(job_id: str) -> bool:
    """Resume a paused job."""
    if not _scheduler:
        return False

    try:
        _scheduler.resume_job(job_id)
        logger.info(f"Resumed job: {job_id}")
        return True
    except Exception as e:
        logger.error(f"Failed to resume job {job_id}: {e}")
        return False
