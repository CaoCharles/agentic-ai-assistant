"""ReAct (Reasoning + Acting) Engine implementation using Anthropic Tool Use."""
import json
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Awaitable, Callable, Protocol

import anthropic

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# ============ Data Classes ============


class StepType(str, Enum):
    """ReAct step types."""

    THOUGHT = "thought"
    ACTION = "action"
    OBSERVATION = "observation"
    FINAL_ANSWER = "final_answer"
    ERROR = "error"


@dataclass
class Thought:
    """Represents a reasoning step."""

    content: str
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": StepType.THOUGHT.value,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class Action:
    """Represents an action to be executed."""

    agent_name: str
    input_data: dict[str, Any]
    tool_use_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": StepType.ACTION.value,
            "agent_name": self.agent_name,
            "input_data": self.input_data,
            "tool_use_id": self.tool_use_id,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class Observation:
    """Represents the result of an action."""

    content: str
    agent_name: str
    success: bool = True
    tool_use_id: str = ""
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": StepType.OBSERVATION.value,
            "content": self.content,
            "agent_name": self.agent_name,
            "success": self.success,
            "tool_use_id": self.tool_use_id,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class ReActStep:
    """A single step in the ReAct loop (unified type for compatibility)."""

    step_type: StepType
    content: str
    action_name: str | None = None
    action_input: dict[str, Any] | None = None
    tool_use_id: str | None = None
    success: bool = True
    timestamp: datetime = field(default_factory=datetime.now)

    @classmethod
    def from_thought(cls, thought: Thought) -> "ReActStep":
        return cls(
            step_type=StepType.THOUGHT,
            content=thought.content,
            timestamp=thought.timestamp,
        )

    @classmethod
    def from_action(cls, action: Action) -> "ReActStep":
        return cls(
            step_type=StepType.ACTION,
            content=f"Calling {action.agent_name}",
            action_name=action.agent_name,
            action_input=action.input_data,
            tool_use_id=action.tool_use_id,
            timestamp=action.timestamp,
        )

    @classmethod
    def from_observation(cls, observation: Observation) -> "ReActStep":
        return cls(
            step_type=StepType.OBSERVATION,
            content=observation.content,
            action_name=observation.agent_name,
            tool_use_id=observation.tool_use_id,
            success=observation.success,
            timestamp=observation.timestamp,
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "step_type": self.step_type.value,
            "content": self.content,
            "action_name": self.action_name,
            "action_input": self.action_input,
            "tool_use_id": self.tool_use_id,
            "success": self.success,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class ExecutionTrace:
    """Complete execution trace of a ReAct run."""

    trace_id: str
    user_input: str
    steps: list[ReActStep] = field(default_factory=list)
    thoughts: list[Thought] = field(default_factory=list)
    actions: list[Action] = field(default_factory=list)
    observations: list[Observation] = field(default_factory=list)
    started_at: datetime = field(default_factory=datetime.now)
    completed_at: datetime | None = None
    total_iterations: int = 0
    success: bool = False
    final_answer: str = ""
    error: str | None = None

    def add_thought(self, thought: Thought) -> None:
        self.thoughts.append(thought)
        self.steps.append(ReActStep.from_thought(thought))

    def add_action(self, action: Action) -> None:
        self.actions.append(action)
        self.steps.append(ReActStep.from_action(action))

    def add_observation(self, observation: Observation) -> None:
        self.observations.append(observation)
        self.steps.append(ReActStep.from_observation(observation))

    def complete(self, success: bool, answer: str = "", error: str | None = None) -> None:
        self.completed_at = datetime.now()
        self.success = success
        self.final_answer = answer
        self.error = error

    def to_dict(self) -> dict[str, Any]:
        return {
            "trace_id": self.trace_id,
            "user_input": self.user_input,
            "steps": [s.to_dict() for s in self.steps],
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "total_iterations": self.total_iterations,
            "success": self.success,
            "final_answer": self.final_answer,
            "error": self.error,
        }


@dataclass
class ReActResult:
    """Result of ReAct execution."""

    success: bool
    answer: str
    steps: list[ReActStep]
    trace: ExecutionTrace
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "answer": self.answer,
            "steps": [s.to_dict() for s in self.steps],
            "trace": self.trace.to_dict(),
            "error": self.error,
        }


# ============ Callback Protocol ============


class ReActCallbacks(Protocol):
    """Protocol for ReAct callbacks."""

    async def on_thought(self, thought: Thought) -> None: ...
    async def on_action(self, action: Action) -> None: ...
    async def on_observation(self, observation: Observation) -> None: ...
    async def on_complete(self, result: ReActResult) -> None: ...


@dataclass
class SimpleCallbacks:
    """Simple callback implementation."""

    on_thought_fn: Callable[[Thought], Awaitable[None]] | None = None
    on_action_fn: Callable[[Action], Awaitable[None]] | None = None
    on_observation_fn: Callable[[Observation], Awaitable[None]] | None = None
    on_complete_fn: Callable[[ReActResult], Awaitable[None]] | None = None

    async def on_thought(self, thought: Thought) -> None:
        if self.on_thought_fn:
            await self.on_thought_fn(thought)

    async def on_action(self, action: Action) -> None:
        if self.on_action_fn:
            await self.on_action_fn(action)

    async def on_observation(self, observation: Observation) -> None:
        if self.on_observation_fn:
            await self.on_observation_fn(observation)

    async def on_complete(self, result: ReActResult) -> None:
        if self.on_complete_fn:
            await self.on_complete_fn(result)


# ============ Agent Protocol ============


class AgentProtocol(Protocol):
    """Protocol that agents must implement."""

    name: str
    description: str

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]: ...

    def get_tool_schema(self) -> dict[str, Any]: ...


# ============ ReAct Engine ============


class ReActEngine:
    """ReAct engine using Anthropic's tool use for structured reasoning."""

    SYSTEM_PROMPT = """You are a helpful AI assistant that uses the ReAct (Reasoning + Acting) pattern to solve problems.

For each user request:
1. THINK about what needs to be done - always express your reasoning in your response text
2. ACT by using the appropriate tool if needed
3. OBSERVE the result and continue reasoning
4. Repeat until you have enough information to provide a final answer

Guidelines:
- Always explain your thinking process in the response text before using tools
- Use tools when you need external information or to perform actions
- After getting tool results, analyze them and decide next steps
- When you have enough information, provide a comprehensive final answer
- If a tool returns an error, try to handle it gracefully or use alternative approaches

Available tools will help you with: weather queries, calculations, reminders, web searches, and custom tasks."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        max_iterations: int | None = None,
    ):
        """Initialize the ReAct engine.

        Args:
            api_key: Anthropic API key (defaults to settings)
            model: Model to use (defaults to settings)
            max_iterations: Maximum reasoning iterations (defaults to settings)
        """
        self.client = anthropic.Anthropic(
            api_key=api_key or settings.anthropic_api_key
        )
        self.model = model or settings.default_model
        self.max_iterations = max_iterations or settings.max_react_iterations

        # Agent registry
        self._agents: dict[str, AgentProtocol] = {}
        self._agent_schemas: dict[str, dict[str, Any]] = {}

        logger.info(
            f"ReActEngine initialized with model={self.model}, "
            f"max_iterations={self.max_iterations}"
        )

    # ============ Agent Management ============

    def register_agent(self, agent: AgentProtocol) -> None:
        """Register an agent with the engine.

        Args:
            agent: Agent instance implementing AgentProtocol
        """
        self._agents[agent.name] = agent
        self._agent_schemas[agent.name] = agent.get_tool_schema()
        logger.info(f"Registered agent: {agent.name}")

    def register_agent_simple(
        self,
        name: str,
        handler: Callable[[dict[str, Any]], Awaitable[dict[str, Any]]],
        description: str,
        parameters: dict[str, Any] | None = None,
    ) -> None:
        """Register an agent using simple handler function.

        Args:
            name: Agent name
            handler: Async function that handles the agent execution
            description: Agent description
            parameters: JSON Schema for input parameters
        """
        # Create a wrapper agent
        class SimpleAgent:
            def __init__(self, name: str, handler: Callable, description: str, params: dict):
                self.name = name
                self.description = description
                self._handler = handler
                self._params = params or {
                    "type": "object",
                    "properties": {
                        "input": {"type": "string", "description": "Input for the agent"}
                    },
                }

            async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
                return await self._handler(input_data)

            def get_tool_schema(self) -> dict[str, Any]:
                return {
                    "name": self.name,
                    "description": self.description,
                    "input_schema": self._params,
                }

        agent = SimpleAgent(name, handler, description, parameters)
        self.register_agent(agent)

    def unregister_agent(self, name: str) -> bool:
        """Unregister an agent from the engine.

        Args:
            name: Agent name to unregister

        Returns:
            True if agent was unregistered, False if not found
        """
        if name in self._agents:
            del self._agents[name]
            del self._agent_schemas[name]
            logger.info(f"Unregistered agent: {name}")
            return True
        return False

    def get_agent(self, name: str) -> AgentProtocol | None:
        """Get an agent by name."""
        return self._agents.get(name)

    def list_agents(self) -> list[dict[str, str]]:
        """List all registered agents."""
        return [
            {"name": agent.name, "description": agent.description}
            for agent in self._agents.values()
        ]

    def _get_tools(self) -> list[dict[str, Any]]:
        """Get tool definitions for all registered agents."""
        return list(self._agent_schemas.values())

    # ============ Execution ============

    async def _execute_agent(
        self,
        agent_name: str,
        input_data: dict[str, Any],
    ) -> tuple[str, bool]:
        """Execute an agent and return the result.

        Args:
            agent_name: Name of the agent to execute
            input_data: Input data for the agent

        Returns:
            Tuple of (result_string, success_bool)
        """
        if agent_name not in self._agents:
            return f"Error: Unknown agent '{agent_name}'. Available: {list(self._agents.keys())}", False

        try:
            agent = self._agents[agent_name]
            result = await agent.execute(input_data)
            return json.dumps(result, ensure_ascii=False, indent=2), True
        except Exception as e:
            logger.error(f"Error executing agent {agent_name}: {e}", exc_info=True)
            return f"Error executing {agent_name}: {str(e)}", False

    async def run(
        self,
        user_input: str,
        callbacks: ReActCallbacks | None = None,
        on_step: Callable[[ReActStep], Awaitable[None] | None] | None = None,
        context: dict[str, Any] | None = None,
    ) -> ReActResult:
        """Run the ReAct loop for a user input.

        Args:
            user_input: The user's input/query
            callbacks: Callback object for step notifications
            on_step: Simple callback for each step (alternative to callbacks)
            context: Additional context to include in the conversation

        Returns:
            ReActResult with the final answer and execution trace
        """
        # Initialize trace
        trace = ExecutionTrace(
            trace_id=str(uuid.uuid4()),
            user_input=user_input,
        )

        # Get tools
        tools = self._get_tools()
        if not tools:
            logger.warning("No agents registered, running without tools")

        # Build messages
        messages: list[dict[str, Any]] = []

        # Add context if provided
        if context:
            context_str = json.dumps(context, ensure_ascii=False)
            messages.append({
                "role": "user",
                "content": f"Context information: {context_str}",
            })
            messages.append({
                "role": "assistant",
                "content": "I understand the context. How can I help you?",
            })

        # Add user input
        messages.append({"role": "user", "content": user_input})

        # Main ReAct loop
        for iteration in range(self.max_iterations):
            trace.total_iterations = iteration + 1
            logger.info(f"ReAct iteration {iteration + 1}/{self.max_iterations}")

            try:
                # Call Claude with tools
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    system=self.SYSTEM_PROMPT,
                    tools=tools if tools else None,
                    messages=messages,
                )

                # Process response content
                assistant_content = []
                tool_uses = []
                text_content = ""

                for block in response.content:
                    if block.type == "text":
                        text_content += block.text
                        assistant_content.append({"type": "text", "text": block.text})
                    elif block.type == "tool_use":
                        tool_uses.append(block)
                        assistant_content.append({
                            "type": "tool_use",
                            "id": block.id,
                            "name": block.name,
                            "input": block.input,
                        })

                # Record thought if there's text content
                if text_content.strip():
                    thought = Thought(content=text_content.strip())
                    trace.add_thought(thought)

                    if callbacks:
                        await callbacks.on_thought(thought)
                    if on_step:
                        result = on_step(ReActStep.from_thought(thought))
                        if result is not None:
                            await result

                # Add assistant message to conversation
                messages.append({"role": "assistant", "content": assistant_content})

                # Check if we're done (no tool use and stop reason is end_turn)
                if response.stop_reason == "end_turn" and not tool_uses:
                    # Final answer
                    final_step = ReActStep(
                        step_type=StepType.FINAL_ANSWER,
                        content=text_content.strip(),
                    )
                    trace.steps.append(final_step)
                    trace.complete(success=True, answer=text_content.strip())

                    result = ReActResult(
                        success=True,
                        answer=text_content.strip(),
                        steps=trace.steps,
                        trace=trace,
                    )

                    if callbacks:
                        await callbacks.on_complete(result)

                    return result

                # Process tool uses
                if tool_uses:
                    tool_results = []

                    for tool_use in tool_uses:
                        # Record action
                        action = Action(
                            agent_name=tool_use.name,
                            input_data=tool_use.input if isinstance(tool_use.input, dict) else {},
                            tool_use_id=tool_use.id,
                        )
                        trace.add_action(action)

                        if callbacks:
                            await callbacks.on_action(action)
                        if on_step:
                            result = on_step(ReActStep.from_action(action))
                            if result is not None:
                                await result

                        # Execute the agent
                        result_str, success = await self._execute_agent(
                            tool_use.name,
                            tool_use.input if isinstance(tool_use.input, dict) else {},
                        )

                        # Record observation
                        observation = Observation(
                            content=result_str,
                            agent_name=tool_use.name,
                            success=success,
                            tool_use_id=tool_use.id,
                        )
                        trace.add_observation(observation)

                        if callbacks:
                            await callbacks.on_observation(observation)
                        if on_step:
                            step_result = on_step(ReActStep.from_observation(observation))
                            if step_result is not None:
                                await step_result

                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": tool_use.id,
                            "content": result_str,
                            "is_error": not success,
                        })

                    # Add tool results to conversation
                    messages.append({"role": "user", "content": tool_results})

            except anthropic.APIError as e:
                logger.error(f"Anthropic API error: {e}")
                trace.complete(success=False, error=f"API Error: {str(e)}")
                return ReActResult(
                    success=False,
                    answer="",
                    steps=trace.steps,
                    trace=trace,
                    error=f"API Error: {str(e)}",
                )
            except Exception as e:
                logger.error(f"Error in ReAct loop: {e}", exc_info=True)
                trace.complete(success=False, error=str(e))
                return ReActResult(
                    success=False,
                    answer="",
                    steps=trace.steps,
                    trace=trace,
                    error=str(e),
                )

        # Max iterations reached
        logger.warning(f"Max iterations ({self.max_iterations}) reached")
        trace.complete(
            success=False,
            answer="I wasn't able to complete the task within the allowed iterations.",
            error="Max iterations exceeded",
        )

        return ReActResult(
            success=False,
            answer="Maximum iterations reached. Here's what I found so far: " +
                   (trace.steps[-1].content if trace.steps else "No progress made."),
            steps=trace.steps,
            trace=trace,
            error="Max iterations exceeded",
        )

    async def run_simple(
        self,
        user_input: str,
        on_step: Callable[[ReActStep], None] | None = None,
    ) -> ReActResult:
        """Simplified run method for backward compatibility.

        Args:
            user_input: The user's input/query
            on_step: Synchronous callback for each step

        Returns:
            ReActResult with the final answer
        """
        # Wrap sync callback in async
        async def async_on_step(step: ReActStep) -> None:
            if on_step:
                on_step(step)

        return await self.run(user_input, on_step=async_on_step)


# ============ Factory Function ============


def create_react_engine(
    api_key: str | None = None,
    model: str | None = None,
    max_iterations: int | None = None,
) -> ReActEngine:
    """Create a new ReActEngine instance.

    Args:
        api_key: Anthropic API key (optional, uses settings if not provided)
        model: Model to use (optional, uses settings if not provided)
        max_iterations: Maximum iterations (optional, uses settings if not provided)

    Returns:
        Configured ReActEngine instance
    """
    return ReActEngine(
        api_key=api_key,
        model=model,
        max_iterations=max_iterations,
    )
