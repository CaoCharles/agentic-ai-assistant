"""Reminder agent implementation with reminders and todos support."""
import uuid
from datetime import datetime, timedelta
from typing import Any

from app.agents.base import BaseAgent


class ReminderAgent(BaseAgent):
    """Agent for managing reminders and todos.
    
    Supports:
    - add_reminder(title, datetime, repeat) - 新增提醒
    - list_reminders() - 列出所有提醒
    - delete_reminder(id) - 刪除提醒
    - add_todo(title, priority) - 新增待辦事項
    - list_todos() - 列出所有待辦事項
    - complete_todo(id) - 完成待辦事項
    """

    name = "reminder"
    description = "Manage reminders and todos. Create, list, delete reminders with optional repeat. Add, list, and complete todos with priority levels."

    # In-memory storage (replace with database in production)
    _reminders: dict[str, dict[str, Any]] = {}
    _todos: dict[str, dict[str, Any]] = {}

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "add_reminder", "list_reminders", "delete_reminder",
                        "add_todo", "list_todos", "complete_todo", "delete_todo"
                    ],
                    "description": "Action to perform",
                },
                "title": {
                    "type": "string",
                    "description": "Title of the reminder or todo (required for add_reminder, add_todo)",
                },
                "datetime": {
                    "type": "string",
                    "description": "When to remind - ISO datetime or relative time like 'tomorrow', '30 minutes', '2 hours' (optional for add_reminder)",
                },
                "repeat": {
                    "type": "string",
                    "enum": ["none", "daily", "weekly", "monthly"],
                    "default": "none",
                    "description": "Repeat frequency for reminders",
                },
                "id": {
                    "type": "string",
                    "description": "Item ID (required for delete_reminder, complete_todo, delete_todo)",
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high"],
                    "default": "medium",
                    "description": "Priority level for todos",
                },
                "description": {
                    "type": "string",
                    "description": "Additional description for the reminder or todo",
                },
            },
            "required": ["action"],
        }

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute reminder/todo operation."""
        action = input_data.get("action", "")

        actions_map = {
            "add_reminder": self._add_reminder,
            "list_reminders": self._list_reminders,
            "delete_reminder": self._delete_reminder,
            "add_todo": self._add_todo,
            "list_todos": self._list_todos,
            "complete_todo": self._complete_todo,
            "delete_todo": self._delete_todo,
        }

        handler = actions_map.get(action)
        if handler:
            return await handler(input_data)
        else:
            return {"error": f"Unknown action: {action}. Valid actions: {list(actions_map.keys())}"}

    # ===== Reminder Methods =====

    async def _add_reminder(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Add a new reminder."""
        title = input_data.get("title", "")
        if not title:
            return {"error": "Title is required for add_reminder"}

        datetime_str = input_data.get("datetime", "")
        repeat = input_data.get("repeat", "none")
        description = input_data.get("description", "")

        reminder_time = None
        if datetime_str:
            try:
                reminder_time = datetime.fromisoformat(datetime_str.replace("Z", "+00:00"))
            except ValueError:
                reminder_time = self._parse_relative_time(datetime_str)

        reminder_id = str(uuid.uuid4())[:8]
        reminder = {
            "id": reminder_id,
            "title": title,
            "description": description,
            "datetime": reminder_time.isoformat() if reminder_time else None,
            "repeat": repeat,
            "created_at": datetime.now().isoformat(),
            "status": "pending",
        }

        self._reminders[reminder_id] = reminder

        return {
            "action": "add_reminder",
            "message": "Reminder created successfully",
            "reminder": reminder,
        }

    async def _list_reminders(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """List all reminders."""
        reminders = list(self._reminders.values())
        reminders.sort(
            key=lambda r: (r.get("datetime") or "9999", r.get("created_at", ""))
        )

        return {
            "action": "list_reminders",
            "count": len(reminders),
            "reminders": reminders,
        }

    async def _delete_reminder(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Delete a reminder."""
        reminder_id = input_data.get("id", "")
        if not reminder_id:
            return {"error": "Reminder ID is required for delete_reminder"}

        if reminder_id in self._reminders:
            deleted = self._reminders.pop(reminder_id)
            return {
                "action": "delete_reminder",
                "message": "Reminder deleted successfully",
                "deleted": deleted,
            }

        return {"error": f"Reminder not found: {reminder_id}"}

    # ===== Todo Methods =====

    async def _add_todo(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Add a new todo item."""
        title = input_data.get("title", "")
        if not title:
            return {"error": "Title is required for add_todo"}

        priority = input_data.get("priority", "medium")
        description = input_data.get("description", "")

        todo_id = str(uuid.uuid4())[:8]
        todo = {
            "id": todo_id,
            "title": title,
            "description": description,
            "priority": priority,
            "completed": False,
            "created_at": datetime.now().isoformat(),
            "completed_at": None,
        }

        self._todos[todo_id] = todo

        return {
            "action": "add_todo",
            "message": "Todo created successfully",
            "todo": todo,
        }

    async def _list_todos(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """List all todos."""
        todos = list(self._todos.values())
        
        # Sort by priority (high > medium > low), then incomplete first
        priority_order = {"high": 0, "medium": 1, "low": 2}
        todos.sort(
            key=lambda t: (
                t.get("completed", False),
                priority_order.get(t.get("priority", "medium"), 1),
                t.get("created_at", ""),
            )
        )

        incomplete_count = sum(1 for t in todos if not t.get("completed"))

        return {
            "action": "list_todos",
            "count": len(todos),
            "incomplete_count": incomplete_count,
            "completed_count": len(todos) - incomplete_count,
            "todos": todos,
        }

    async def _complete_todo(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Mark a todo as complete."""
        todo_id = input_data.get("id", "")
        if not todo_id:
            return {"error": "Todo ID is required for complete_todo"}

        if todo_id in self._todos:
            self._todos[todo_id]["completed"] = True
            self._todos[todo_id]["completed_at"] = datetime.now().isoformat()
            return {
                "action": "complete_todo",
                "message": "Todo completed successfully",
                "todo": self._todos[todo_id],
            }

        return {"error": f"Todo not found: {todo_id}"}

    async def _delete_todo(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Delete a todo."""
        todo_id = input_data.get("id", "")
        if not todo_id:
            return {"error": "Todo ID is required for delete_todo"}

        if todo_id in self._todos:
            deleted = self._todos.pop(todo_id)
            return {
                "action": "delete_todo",
                "message": "Todo deleted successfully",
                "deleted": deleted,
            }

        return {"error": f"Todo not found: {todo_id}"}

    # ===== Helper Methods =====

    def _parse_relative_time(self, time_str: str) -> datetime | None:
        """Parse relative time expressions like '5 minutes', '2 hours', 'tomorrow'."""
        import re

        time_str = time_str.lower().strip()
        now = datetime.now()

        # Handle common expressions
        if time_str == "tomorrow":
            return now.replace(hour=9, minute=0, second=0, microsecond=0) + timedelta(days=1)
        elif time_str == "next week":
            return now + timedelta(weeks=1)
        elif time_str == "next month":
            return now + timedelta(days=30)
        elif time_str == "today":
            return now.replace(hour=18, minute=0, second=0, microsecond=0)
        elif time_str == "tonight":
            return now.replace(hour=20, minute=0, second=0, microsecond=0)

        # Handle "X minutes/hours/days" format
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

        # Handle "in X minutes/hours" format
        match = re.match(r"in\s+(\d+)\s*(minute|min|hour|hr|day|week)s?", time_str)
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
