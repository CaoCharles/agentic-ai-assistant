"""Scheduler router for managing scheduled tasks."""
import logging
import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, HTTPException

from app.models.schemas import ScheduleCreate, ScheduleInfo, ScheduleType
from app.scheduler import add_job, remove_job, get_jobs, get_scheduler
from app.agents.base import agent_registry

logger = logging.getLogger(__name__)
router = APIRouter()

# Store for schedule metadata (in production, use database)
_schedules: dict[str, dict[str, Any]] = {}


async def _execute_scheduled_agent(schedule_id: str, agent_id: str, input_data: dict):
    """Execute a scheduled agent task."""
    logger.info(f"Executing scheduled task: {schedule_id} -> agent: {agent_id}")

    agent = agent_registry.get(agent_id)
    if not agent:
        logger.error(f"Agent not found for scheduled task: {agent_id}")
        return

    try:
        result = await agent(input_data)
        logger.info(f"Scheduled task {schedule_id} completed: {result}")

        # Update last run time
        if schedule_id in _schedules:
            _schedules[schedule_id]["last_run"] = datetime.now().isoformat()

    except Exception as e:
        logger.error(f"Scheduled task {schedule_id} failed: {e}")


@router.get("/")
async def list_schedules() -> list[dict[str, Any]]:
    """List all scheduled tasks."""
    jobs = get_jobs()
    job_map = {job["id"]: job for job in jobs}

    schedules = []
    for schedule_id, schedule_data in _schedules.items():
        job_info = job_map.get(schedule_id, {})
        schedules.append({
            **schedule_data,
            "next_run": job_info.get("next_run"),
        })

    return schedules


@router.get("/{schedule_id}")
async def get_schedule(schedule_id: str) -> dict[str, Any]:
    """Get details of a specific schedule."""
    if schedule_id not in _schedules:
        raise HTTPException(status_code=404, detail=f"Schedule not found: {schedule_id}")

    jobs = get_jobs()
    job_info = next((j for j in jobs if j["id"] == schedule_id), {})

    return {
        **_schedules[schedule_id],
        "next_run": job_info.get("next_run"),
    }


@router.post("/", status_code=201)
async def create_schedule(schedule_data: ScheduleCreate) -> dict[str, Any]:
    """Create a new scheduled task."""
    # Verify agent exists
    agent = agent_registry.get(schedule_data.agent_id)
    if not agent:
        raise HTTPException(
            status_code=400,
            detail=f"Agent not found: {schedule_data.agent_id}",
        )

    schedule_id = str(uuid.uuid4())[:8]

    # Add job to scheduler
    success = add_job(
        job_id=schedule_id,
        func=_execute_scheduled_agent,
        schedule_type=schedule_data.schedule_type.value,
        schedule_config=schedule_data.schedule_config,
        schedule_id=schedule_id,
        agent_id=schedule_data.agent_id,
        input_data=schedule_data.input_data,
    )

    if not success:
        raise HTTPException(status_code=500, detail="Failed to create schedule")

    # Store schedule metadata
    _schedules[schedule_id] = {
        "id": schedule_id,
        "name": schedule_data.name,
        "agent_id": schedule_data.agent_id,
        "schedule_type": schedule_data.schedule_type.value,
        "schedule_config": schedule_data.schedule_config,
        "input_data": schedule_data.input_data,
        "enabled": True,
        "created_at": datetime.now().isoformat(),
        "last_run": None,
    }

    logger.info(f"Created schedule: {schedule_id}")

    return {
        **_schedules[schedule_id],
        "message": "Schedule created successfully",
    }


@router.delete("/{schedule_id}")
async def delete_schedule(schedule_id: str) -> dict[str, str]:
    """Delete a scheduled task."""
    if schedule_id not in _schedules:
        raise HTTPException(status_code=404, detail=f"Schedule not found: {schedule_id}")

    if remove_job(schedule_id):
        del _schedules[schedule_id]
        logger.info(f"Deleted schedule: {schedule_id}")
        return {"message": f"Schedule '{schedule_id}' deleted successfully"}

    raise HTTPException(status_code=500, detail="Failed to delete schedule")


@router.post("/{schedule_id}/toggle")
async def toggle_schedule(schedule_id: str) -> dict[str, Any]:
    """Enable or disable a schedule."""
    if schedule_id not in _schedules:
        raise HTTPException(status_code=404, detail=f"Schedule not found: {schedule_id}")

    scheduler = get_scheduler()
    if not scheduler:
        raise HTTPException(status_code=500, detail="Scheduler not available")

    current_state = _schedules[schedule_id]["enabled"]

    try:
        if current_state:
            scheduler.pause_job(schedule_id)
            _schedules[schedule_id]["enabled"] = False
            logger.info(f"Paused schedule: {schedule_id}")
        else:
            scheduler.resume_job(schedule_id)
            _schedules[schedule_id]["enabled"] = True
            logger.info(f"Resumed schedule: {schedule_id}")

        return {
            "id": schedule_id,
            "enabled": _schedules[schedule_id]["enabled"],
            "message": f"Schedule {'enabled' if _schedules[schedule_id]['enabled'] else 'disabled'}",
        }
    except Exception as e:
        logger.error(f"Failed to toggle schedule {schedule_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{schedule_id}/run")
async def run_schedule_now(schedule_id: str) -> dict[str, Any]:
    """Manually trigger a scheduled task to run immediately."""
    if schedule_id not in _schedules:
        raise HTTPException(status_code=404, detail=f"Schedule not found: {schedule_id}")

    schedule = _schedules[schedule_id]

    try:
        await _execute_scheduled_agent(
            schedule_id=schedule_id,
            agent_id=schedule["agent_id"],
            input_data=schedule.get("input_data", {}),
        )

        return {
            "id": schedule_id,
            "message": "Schedule executed successfully",
            "last_run": _schedules[schedule_id]["last_run"],
        }
    except Exception as e:
        logger.error(f"Failed to run schedule {schedule_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))
