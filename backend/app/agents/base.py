"""Base agent class, registry, and dynamic agent support."""
import json
import logging
from abc import ABC, abstractmethod
from typing import Any

import anthropic

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class BaseAgent(ABC):
    """Base class for all agents.

    All agents must implement:
    - name: Unique identifier for the agent
    - description: Human-readable description
    - execute(): Async method to perform the agent's task
    - get_tool_schema(): Returns the tool schema for Anthropic API
    - get_input_schema(): Returns the JSON schema for input parameters
    """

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

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters.

        Override this method to define custom input schema.

        Returns:
            JSON Schema object describing the input parameters.
        """
        return {
            "type": "object",
            "properties": {
                "input": {
                    "type": "string",
                    "description": "Input for the agent",
                }
            },
            "required": [],
        }

    def get_tool_schema(self) -> dict[str, Any]:
        """Get the tool schema for Anthropic API tool use.

        Returns:
            Tool definition compatible with Anthropic API.
        """
        return {
            "name": self.name,
            "description": self.description,
            "input_schema": self.get_input_schema(),
        }

    async def __call__(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Allow agent to be called directly."""
        self.logger.info(f"Executing agent with input: {input_data}")
        try:
            result = await self.execute(input_data)
            self.logger.info("Agent execution successful")
            return result
        except Exception as e:
            self.logger.error(f"Agent execution failed: {e}")
            raise

    def validate_input(self, input_data: dict[str, Any]) -> tuple[bool, str | None]:
        """Validate input data against the schema.

        Args:
            input_data: Input data to validate.

        Returns:
            Tuple of (is_valid, error_message).
        """
        schema = self.get_input_schema()
        required = schema.get("required", [])

        for field in required:
            if field not in input_data:
                return False, f"Missing required field: {field}"

        return True, None


class DynamicAgent(BaseAgent):
    """An agent that can be dynamically created from configuration.

    This agent uses Claude to process requests based on a prompt template.
    """

    def __init__(
        self,
        name: str,
        description: str,
        prompt_template: str,
        input_schema: dict[str, Any] | None = None,
        config: dict[str, Any] | None = None,
    ):
        """Initialize a dynamic agent.

        Args:
            name: Unique identifier for the agent.
            description: Human-readable description.
            prompt_template: Template string for generating prompts.
                            Use {variable} for substitution.
            input_schema: JSON Schema for input parameters.
            config: Additional configuration options.
        """
        self.name = name
        self.description = description
        self.prompt_template = prompt_template
        self._input_schema = input_schema or self._infer_schema_from_template()
        self.config = config or {}

        # Initialize Claude client for dynamic processing
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

        super().__init__()

    def _infer_schema_from_template(self) -> dict[str, Any]:
        """Infer JSON schema from prompt template variables."""
        import re

        # Find all {variable} patterns
        variables = re.findall(r"\{(\w+)\}", self.prompt_template)

        properties = {}
        for var in variables:
            properties[var] = {
                "type": "string",
                "description": f"Value for {var}",
            }

        return {
            "type": "object",
            "properties": properties,
            "required": list(set(variables)),
        }

    def get_input_schema(self) -> dict[str, Any]:
        """Get the JSON Schema for input parameters."""
        return self._input_schema

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        """Execute the dynamic agent.

        Args:
            input_data: Input parameters matching the schema.

        Returns:
            Result from Claude processing the formatted prompt.
        """
        # Validate input
        is_valid, error = self.validate_input(input_data)
        if not is_valid:
            return {"error": error, "success": False}

        try:
            # Format the prompt template
            prompt = self.prompt_template.format(**input_data)
        except KeyError as e:
            return {"error": f"Missing variable in input: {e}", "success": False}

        # Check if we should use Claude for processing
        use_claude = self.config.get("use_claude", True)

        if use_claude:
            try:
                response = self._client.messages.create(
                    model=self.config.get("model", settings.default_model),
                    max_tokens=self.config.get("max_tokens", 1024),
                    messages=[{"role": "user", "content": prompt}],
                )

                result_text = response.content[0].text

                return {
                    "success": True,
                    "agent": self.name,
                    "result": result_text,
                    "prompt_used": prompt,
                }
            except Exception as e:
                self.logger.error(f"Claude API error: {e}")
                return {
                    "success": False,
                    "error": f"AI processing failed: {str(e)}",
                    "prompt_used": prompt,
                }
        else:
            # Just return the formatted prompt without AI processing
            return {
                "success": True,
                "agent": self.name,
                "formatted_prompt": prompt,
                "input": input_data,
            }

    def to_dict(self) -> dict[str, Any]:
        """Serialize the agent to a dictionary."""
        return {
            "name": self.name,
            "description": self.description,
            "prompt_template": self.prompt_template,
            "input_schema": self._input_schema,
            "config": self.config,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DynamicAgent":
        """Create a DynamicAgent from a dictionary.

        Args:
            data: Dictionary containing agent configuration.

        Returns:
            New DynamicAgent instance.
        """
        return cls(
            name=data["name"],
            description=data["description"],
            prompt_template=data["prompt_template"],
            input_schema=data.get("input_schema"),
            config=data.get("config", {}),
        )


class AgentRegistry:
    """Registry for managing agents."""

    _instance = None
    _agents: dict[str, BaseAgent]

    def __new__(cls):
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._agents = {}
        return cls._instance

    def register(self, agent: BaseAgent) -> None:
        """Register an agent.

        Args:
            agent: Agent instance to register.
        """
        self._agents[agent.name] = agent
        logger.info(f"Registered agent: {agent.name}")

    def unregister(self, name: str) -> bool:
        """Unregister an agent.

        Args:
            name: Name of agent to unregister.

        Returns:
            True if agent was unregistered, False if not found.
        """
        if name in self._agents:
            del self._agents[name]
            logger.info(f"Unregistered agent: {name}")
            return True
        return False

    def get(self, name: str) -> BaseAgent | None:
        """Get an agent by name.

        Args:
            name: Agent name.

        Returns:
            Agent instance or None if not found.
        """
        return self._agents.get(name)

    def list_agents(self) -> list[dict[str, str]]:
        """List all registered agents.

        Returns:
            List of agent info dictionaries.
        """
        return [
            {"name": agent.name, "description": agent.description}
            for agent in self._agents.values()
        ]

    def get_all(self) -> dict[str, BaseAgent]:
        """Get all registered agents.

        Returns:
            Dictionary of all agents.
        """
        return self._agents.copy()

    def get_tool_schemas(self) -> list[dict[str, Any]]:
        """Get tool schemas for all registered agents.

        Returns:
            List of tool schemas for Anthropic API.
        """
        return [agent.get_tool_schema() for agent in self._agents.values()]

    def create_dynamic_agent(
        self,
        name: str,
        description: str,
        prompt_template: str,
        input_schema: dict[str, Any] | None = None,
        config: dict[str, Any] | None = None,
        register: bool = True,
    ) -> DynamicAgent:
        """Create and optionally register a dynamic agent.

        Args:
            name: Agent name.
            description: Agent description.
            prompt_template: Prompt template string.
            input_schema: Optional input schema.
            config: Optional configuration.
            register: Whether to auto-register the agent.

        Returns:
            The created DynamicAgent.
        """
        agent = DynamicAgent(
            name=name,
            description=description,
            prompt_template=prompt_template,
            input_schema=input_schema,
            config=config,
        )

        if register:
            self.register(agent)

        return agent


# Global registry instance
agent_registry = AgentRegistry()
