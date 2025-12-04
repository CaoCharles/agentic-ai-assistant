"""Reminder agent implementation."""
import uuid
from datetime import datetime
from typing import Any

from app.agents.base import BaseAgent


class ReminderAgent(BaseAgent):
    """Agent for managing reminders."""

    name = "reminder"
    description = "Create, list, and delete reminders. Supports relative times like 'tomorrow', '30 minutes', '2 hours'."

    # In-memory storage (replace with database in production)
    _reminders: dict[str, dict[str, Any]] = {}

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": ["create", "list", "delete"],
                    "description": "Action to perform: 'create' a new reminder, 'list' all reminders, or 'delete' a reminder",
                },
                "title": {
                    "type": "string",
                    "description": "Title of the reminder (required for 'create' action)",
                },
                "time": {
                    "type": "string",
                    "description": "When to remind - ISO datetime or relative time like 'tomorrow', '30 minutes', '2 hours' (optional for 'create')",
                },
                "id": {
                    "type": "string",
                    "description": "Reminder ID (required for 'delete' action)",
                },
            },
            "required": ["action"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Manage reminders."""
        action = input_data.get("action", "list")

        if action == "create":
            return await self._create_reminder(input_data)
        elif action == "list":
            return await self._list_reminders()
        elif action == "delete":
            return await self._delete_reminder(input_data)
        else:
            return {"error": f"Unknown action: {action}"}

    async def _create_reminder(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Create a new reminder."""
        title = input_data.get("title", "")
        if not title:
            return {"error": "Title is required for creating a reminder"}

        time_str = input_data.get("time", "")
        reminder_time = None

        if time_str:
            try:
                # Try parsing ISO format
                reminder_time = datetime.fromisoformat(time_str.replace("Z", "+00:00"))
            except ValueError:
                # Try parsing relative time expressions
                reminder_time = self._parse_relative_time(time_str)

        reminder_id = str(uuid.uuid4())[:8]
        reminder = {
            "id": reminder_id,
            "title": title,
            "time": reminder_time.isoformat() if reminder_time else None,
            "created_at": datetime.now().isoformat(),
            "status": "pending",
        }

        self._reminders[reminder_id] = reminder

        return {
            "message": f"Reminder created successfully",
            "reminder": reminder,
        }

    async def _list_reminders(self) -> dict[str, Any]:
        """List all reminders."""
        reminders = list(self._reminders.values())
        # Sort by time, then by created_at
        reminders.sort(
            key=lambda r: (r.get("time") or "9999", r.get("created_at", ""))
        )

        return {
            "count": len(reminders),
            "reminders": reminders,
        }

    async def _delete_reminder(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Delete a reminder."""
        reminder_id = input_data.get("id", "")
        if not reminder_id:
            return {"error": "Reminder ID is required"}

        if reminder_id in self._reminders:
            deleted = self._reminders.pop(reminder_id)
            return {
                "message": "Reminder deleted successfully",
                "deleted": deleted,
            }

        return {"error": f"Reminder not found: {reminder_id}"}

    def _parse_relative_time(self, time_str: str) -> datetime | None:
        """Parse relative time expressions like '5 minutes', '2 hours', 'tomorrow'."""
        from datetime import timedelta

        time_str = time_str.lower().strip()
        now = datetime.now()

        # Handle common expressions
        if time_str == "tomorrow":
            return now.replace(hour=9, minute=0, second=0) + timedelta(days=1)
        elif time_str == "next week":
            return now + timedelta(weeks=1)
        elif time_str == "next month":
            return now + timedelta(days=30)

        # Handle "X minutes/hours/days" format
        import re

        match = re.match(r"(\d+)\s*(minute|min|hour|hr|day|week)s?", time_str)
        if match:
            amount = int(match.group(1))
            unit = match.group(2)

            if unit in ("minute", "min"):
                return now + timedelta(minutes=amount)
            elif unit in ("hour", "hr"):
                return now + timedelta(hours=amount)
            elif unit == "day":
                return now + timedelta(days=amount)
            elif unit == "week":
                return now + timedelta(weeks=amount)

        return None
