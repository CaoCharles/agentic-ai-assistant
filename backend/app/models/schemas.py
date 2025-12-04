"""Pydantic schemas for API requests and responses."""
from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


# ============ Chat Schemas ============


class ChatMessage(BaseModel):
    """A chat message."""

    role: str = Field(..., description="Message role: user or assistant")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.now)


class ChatRequest(BaseModel):
    """Chat request from client."""

    message: str = Field(..., description="User message")
    session_id: str | None = Field(None, description="Session ID for conversation continuity")


class ReActStepResponse(BaseModel):
    """A single ReAct step in the response."""

    step_type: str = Field(..., description="Type: thought, action, observation, final_answer")
    content: str = Field(..., description="Step content")
    action_name: str | None = Field(None, description="Agent name if action")
    action_input: dict[str, Any] | None = Field(None, description="Action input if action")


class ChatResponse(BaseModel):
    """Chat response to client."""

    success: bool = Field(..., description="Whether the request succeeded")
    answer: str = Field(..., description="Final answer")
    steps: list[ReActStepResponse] = Field(default_factory=list, description="ReAct steps")
    error: str | None = Field(None, description="Error message if failed")


# ============ Agent Schemas ============


class AgentType(str, Enum):
    """Types of agents."""

    BUILTIN = "builtin"
    CUSTOM = "custom"


class AgentInfo(BaseModel):
    """Agent information."""

    id: str = Field(..., description="Unique agent ID")
    name: str = Field(..., description="Agent name")
    description: str = Field(..., description="Agent description")
    agent_type: AgentType = Field(..., description="Agent type")
    enabled: bool = Field(True, description="Whether agent is enabled")
    config: dict[str, Any] = Field(default_factory=dict, description="Agent configuration")
    created_at: datetime = Field(default_factory=datetime.now)


class AgentCreate(BaseModel):
    """Create a new custom agent."""

    name: str = Field(..., description="Agent name", min_length=1, max_length=50)
    description: str = Field(..., description="Agent description")
    prompt_template: str = Field(..., description="Prompt template for the agent")
    config: dict[str, Any] = Field(default_factory=dict, description="Agent configuration")


class AgentUpdate(BaseModel):
    """Update an existing agent."""

    name: str | None = Field(None, description="Agent name")
    description: str | None = Field(None, description="Agent description")
    prompt_template: str | None = Field(None, description="Prompt template")
    enabled: bool | None = Field(None, description="Whether agent is enabled")
    config: dict[str, Any] | None = Field(None, description="Agent configuration")


# ============ Scheduler Schemas ============


class ScheduleType(str, Enum):
    """Types of schedules."""

    CRON = "cron"
    INTERVAL = "interval"
    DATE = "date"


class ScheduleInfo(BaseModel):
    """Schedule information."""

    id: str = Field(..., description="Unique schedule ID")
    name: str = Field(..., description="Schedule name")
    agent_id: str = Field(..., description="Agent to execute")
    schedule_type: ScheduleType = Field(..., description="Schedule type")
    schedule_config: dict[str, Any] = Field(..., description="Schedule configuration")
    enabled: bool = Field(True, description="Whether schedule is enabled")
    last_run: datetime | None = Field(None, description="Last run time")
    next_run: datetime | None = Field(None, description="Next run time")
    created_at: datetime = Field(default_factory=datetime.now)


class ScheduleCreate(BaseModel):
    """Create a new schedule."""

    name: str = Field(..., description="Schedule name")
    agent_id: str = Field(..., description="Agent to execute")
    schedule_type: ScheduleType = Field(..., description="Schedule type")
    schedule_config: dict[str, Any] = Field(
        ...,
        description="Schedule configuration (e.g., cron expression, interval)",
    )
    input_data: dict[str, Any] = Field(
        default_factory=dict, description="Input data for the agent"
    )
