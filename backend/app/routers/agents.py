"""Agents router for managing custom agents."""
import logging
import uuid
from typing import Any

from fastapi import APIRouter, HTTPException

from app.models.schemas import AgentCreate, AgentInfo, AgentUpdate, AgentType
from app.agents.base import agent_registry, BaseAgent
from app.core.react_engine import ReActEngine

logger = logging.getLogger(__name__)
router = APIRouter()

# Store for custom agents (in production, use database)
_custom_agents: dict[str, dict[str, Any]] = {}


class CustomAgent(BaseAgent):
    """A user-defined custom agent."""

    def __init__(self, name: str, description: str, prompt_template: str, config: dict):
        self.name = name
        self.description = description
        self.prompt_template = prompt_template
        self.config = config
        super().__init__()

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute the custom agent using its prompt template."""
        # Format the prompt template with input data
        try:
            prompt = self.prompt_template.format(**input_data)
        except KeyError as e:
            return {"error": f"Missing required input: {e}"}

        # For now, return the formatted prompt as the result
        # In a full implementation, this could call an LLM
        return {
            "agent": self.name,
            "prompt": prompt,
            "input": input_data,
            "message": "Custom agent executed successfully",
        }


@router.get("/")
async def list_agents() -> list[dict[str, Any]]:
    """List all registered agents."""
    agents = []

    # Built-in agents from registry
    for agent in agent_registry.get_all().values():
        agent_type = AgentType.CUSTOM if agent.name in _custom_agents else AgentType.BUILTIN
        agents.append({
            "id": agent.name,
            "name": agent.name,
            "description": agent.description,
            "type": agent_type.value,
            "enabled": True,
        })

    return agents


@router.get("/{agent_id}")
async def get_agent(agent_id: str) -> dict[str, Any]:
    """Get details of a specific agent."""
    agent = agent_registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    agent_type = AgentType.CUSTOM if agent_id in _custom_agents else AgentType.BUILTIN

    result = {
        "id": agent_id,
        "name": agent.name,
        "description": agent.description,
        "type": agent_type.value,
        "enabled": True,
    }

    # Add custom agent specific fields
    if agent_id in _custom_agents:
        result["prompt_template"] = _custom_agents[agent_id].get("prompt_template", "")
        result["config"] = _custom_agents[agent_id].get("config", {})

    return result


@router.post("/", status_code=201)
async def create_agent(agent_data: AgentCreate) -> dict[str, Any]:
    """Create a new custom agent."""
    agent_id = agent_data.name.lower().replace(" ", "_")

    # Check if agent already exists
    if agent_registry.get(agent_id):
        raise HTTPException(
            status_code=400,
            detail=f"Agent with name '{agent_data.name}' already exists",
        )

    # Create the custom agent
    agent = CustomAgent(
        name=agent_id,
        description=agent_data.description,
        prompt_template=agent_data.prompt_template,
        config=agent_data.config,
    )

    # Store custom agent data
    _custom_agents[agent_id] = {
        "prompt_template": agent_data.prompt_template,
        "config": agent_data.config,
    }

    # Register the agent
    agent_registry.register(agent)

    logger.info(f"Created custom agent: {agent_id}")

    return {
        "id": agent_id,
        "name": agent.name,
        "description": agent.description,
        "type": AgentType.CUSTOM.value,
        "enabled": True,
        "message": "Agent created successfully",
    }


@router.put("/{agent_id}")
async def update_agent(agent_id: str, agent_data: AgentUpdate) -> dict[str, Any]:
    """Update an existing custom agent."""
    if agent_id not in _custom_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot update built-in agent: {agent_id}",
        )

    agent = agent_registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    # Update agent properties
    if agent_data.description is not None:
        agent.description = agent_data.description
    if agent_data.prompt_template is not None:
        agent.prompt_template = agent_data.prompt_template
        _custom_agents[agent_id]["prompt_template"] = agent_data.prompt_template
    if agent_data.config is not None:
        agent.config = agent_data.config
        _custom_agents[agent_id]["config"] = agent_data.config

    logger.info(f"Updated custom agent: {agent_id}")

    return {
        "id": agent_id,
        "name": agent.name,
        "description": agent.description,
        "type": AgentType.CUSTOM.value,
        "message": "Agent updated successfully",
    }


@router.delete("/{agent_id}")
async def delete_agent(agent_id: str) -> dict[str, str]:
    """Delete a custom agent."""
    if agent_id not in _custom_agents:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete built-in agent: {agent_id}",
        )

    # Unregister the agent
    if agent_registry.unregister(agent_id):
        del _custom_agents[agent_id]
        logger.info(f"Deleted custom agent: {agent_id}")
        return {"message": f"Agent '{agent_id}' deleted successfully"}

    raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")


@router.post("/{agent_id}/test")
async def test_agent(agent_id: str, input_data: dict[str, Any]) -> dict[str, Any]:
    """Test an agent with sample input."""
    agent = agent_registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    try:
        result = await agent(input_data)
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Error testing agent {agent_id}: {e}")
        return {"success": False, "error": str(e)}
