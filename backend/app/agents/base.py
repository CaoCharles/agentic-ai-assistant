"""Base agent class and registry."""
import logging
from abc import ABC, abstractmethod
from typing import Any

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents."""

    name: str = "base"
    description: str = "Base agent"

    def __init__(self):
        """Initialize the agent."""
        self.logger = logging.getLogger(f"agent.{self.name}")

    @abstractmethod
    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute the agent's task.

        Args:
            input_data: Input parameters for the agent.

        Returns:
            Result of the agent execution.
        """
        pass

    async def __call__(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Allow agent to be called directly."""
        self.logger.info(f"Executing agent with input: {input_data}")
        try:
            result = await self.execute(input_data)
            self.logger.info(f"Agent execution successful")
            return result
        except Exception as e:
            self.logger.error(f"Agent execution failed: {e}")
            raise


class AgentRegistry:
    """Registry for managing agents."""

    _instance = None
    _agents: dict[str, BaseAgent] = {}

    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._agents = {}
        return cls._instance

    def register(self, agent: BaseAgent) -> None:
        """Register an agent."""
        self._agents[agent.name] = agent
        logger.info(f"Registered agent: {agent.name}")

    def unregister(self, name: str) -> bool:
        """Unregister an agent."""
        if name in self._agents:
            del self._agents[name]
            logger.info(f"Unregistered agent: {name}")
            return True
        return False

    def get(self, name: str) -> BaseAgent | None:
        """Get an agent by name."""
        return self._agents.get(name)

    def list_agents(self) -> list[dict[str, str]]:
        """List all registered agents."""
        return [
            {"name": agent.name, "description": agent.description}
            for agent in self._agents.values()
        ]

    def get_all(self) -> dict[str, BaseAgent]:
        """Get all registered agents."""
        return self._agents.copy()


# Global registry instance
agent_registry = AgentRegistry()
