"""Agents router for managing custom agents."""
import logging
from typing import Any

from fastapi import APIRouter, HTTPException

from app.models.schemas import AgentCreate, AgentInfo, AgentUpdate, AgentType
from app.agents.base import agent_registry, DynamicAgent

logger = logging.getLogger(__name__)
router = APIRouter()

# Store for custom agent IDs (to distinguish from built-in)
_custom_agent_ids: set[str] = set()


def _get_react_engine():
    """Get the ReAct engine from the chat router (lazy import to avoid circular)."""
    from app.routers.chat import react_engine
    return react_engine


@router.get("/")
async def list_agents() -> list[dict[str, Any]]:
    """List all registered agents."""
    agents = []

    for agent in agent_registry.get_all().values():
        agent_type = AgentType.CUSTOM if agent.name in _custom_agent_ids else AgentType.BUILTIN
        agents.append({
            "id": agent.name,
            "name": agent.name,
            "description": agent.description,
            "type": agent_type.value,
            "enabled": True,
            "input_schema": agent.get_input_schema(),
        })

    return agents


@router.get("/{agent_id}")
async def get_agent(agent_id: str) -> dict[str, Any]:
    """Get details of a specific agent."""
    agent = agent_registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    agent_type = AgentType.CUSTOM if agent_id in _custom_agent_ids else AgentType.BUILTIN

    result = {
        "id": agent_id,
        "name": agent.name,
        "description": agent.description,
        "type": agent_type.value,
        "enabled": True,
        "input_schema": agent.get_input_schema(),
    }

    # Add custom agent specific fields
    if agent_id in _custom_agent_ids and isinstance(agent, DynamicAgent):
        result["prompt_template"] = agent.prompt_template
        result["config"] = agent.config

    return result


@router.post("/", status_code=201)
async def create_agent(agent_data: AgentCreate) -> dict[str, Any]:
    """Create a new custom agent using DynamicAgent."""
    agent_id = agent_data.name.lower().replace(" ", "_")

    # Check if agent already exists
    if agent_registry.get(agent_id):
        raise HTTPException(
            status_code=400,
            detail=f"Agent with name '{agent_data.name}' already exists",
        )

    # Create the dynamic agent
    agent = DynamicAgent(
        name=agent_id,
        description=agent_data.description,
        prompt_template=agent_data.prompt_template,
        config=agent_data.config,
    )

    # Track as custom agent
    _custom_agent_ids.add(agent_id)

    # Register in agent registry
    agent_registry.register(agent)

    # Also register in the ReAct engine
    try:
        react_engine = _get_react_engine()
        react_engine.register_agent(agent)
    except Exception as e:
        logger.warning(f"Could not register agent with ReAct engine: {e}")

    logger.info(f"Created custom agent: {agent_id}")

    return {
        "id": agent_id,
        "name": agent.name,
        "description": agent.description,
        "type": AgentType.CUSTOM.value,
        "enabled": True,
        "input_schema": agent.get_input_schema(),
        "message": "Agent created successfully",
    }


@router.put("/{agent_id}")
async def update_agent(agent_id: str, agent_data: AgentUpdate) -> dict[str, Any]:
    """Update an existing custom agent."""
    if agent_id not in _custom_agent_ids:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot update built-in agent: {agent_id}",
        )

    agent = agent_registry.get(agent_id)
    if not agent or not isinstance(agent, DynamicAgent):
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    # Update agent properties
    if agent_data.description is not None:
        agent.description = agent_data.description
    if agent_data.prompt_template is not None:
        agent.prompt_template = agent_data.prompt_template
        # Re-infer schema from new template
        agent._input_schema = agent._infer_schema_from_template()
    if agent_data.config is not None:
        agent.config = agent_data.config

    # Re-register with ReAct engine to update tool schema
    try:
        react_engine = _get_react_engine()
        react_engine.unregister_agent(agent_id)
        react_engine.register_agent(agent)
    except Exception as e:
        logger.warning(f"Could not update agent in ReAct engine: {e}")

    logger.info(f"Updated custom agent: {agent_id}")

    return {
        "id": agent_id,
        "name": agent.name,
        "description": agent.description,
        "type": AgentType.CUSTOM.value,
        "input_schema": agent.get_input_schema(),
        "message": "Agent updated successfully",
    }


@router.delete("/{agent_id}")
async def delete_agent(agent_id: str) -> dict[str, str]:
    """Delete a custom agent."""
    if agent_id not in _custom_agent_ids:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete built-in agent: {agent_id}",
        )

    # Unregister from ReAct engine
    try:
        react_engine = _get_react_engine()
        react_engine.unregister_agent(agent_id)
    except Exception as e:
        logger.warning(f"Could not unregister agent from ReAct engine: {e}")

    # Unregister from agent registry
    if agent_registry.unregister(agent_id):
        _custom_agent_ids.discard(agent_id)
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


@router.get("/{agent_id}/schema")
async def get_agent_schema(agent_id: str) -> dict[str, Any]:
    """Get the tool schema for an agent."""
    agent = agent_registry.get(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail=f"Agent not found: {agent_id}")

    return agent.get_tool_schema()
