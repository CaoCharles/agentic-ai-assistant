"""ReAct (Reasoning + Acting) Engine implementation."""
import logging
from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable

import anthropic

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class StepType(str, Enum):
    """ReAct step types."""

    THOUGHT = "thought"
    ACTION = "action"
    OBSERVATION = "observation"
    FINAL_ANSWER = "final_answer"


@dataclass
class ReActStep:
    """A single step in the ReAct loop."""

    step_type: StepType
    content: str
    action_name: str | None = None
    action_input: dict[str, Any] | None = None


@dataclass
class ReActResult:
    """Result of ReAct execution."""

    success: bool
    answer: str
    steps: list[ReActStep]
    error: str | None = None


class ReActEngine:
    """ReAct engine for reasoning and acting."""

    SYSTEM_PROMPT = """You are a helpful AI assistant that uses the ReAct (Reasoning + Acting) pattern to solve problems.

For each user request, you should:
1. THINK: Analyze what needs to be done
2. ACT: Choose and execute an appropriate action using available tools
3. OBSERVE: Review the result of the action
4. Repeat until you have enough information to provide a final answer

Available agents/tools:
{agent_descriptions}

Response Format:
- Use "Thought:" to express your reasoning
- Use "Action:" followed by the agent name to call a tool
- Use "Action Input:" to provide JSON input for the action
- Use "Observation:" will be filled with the action result
- Use "Final Answer:" when you have the complete answer

Example:
Thought: The user wants to know the weather. I should use the weather agent.
Action: weather
Action Input: {{"location": "Taipei"}}
Observation: [Result from weather agent]
Thought: I now have the weather information.
Final Answer: The weather in Taipei is...

Always think step by step and use tools when needed."""

    def __init__(self):
        """Initialize the ReAct engine."""
        self.client = anthropic.Anthropic(api_key=settings.anthropic_api_key)
        self.agents: dict[str, Callable] = {}
        self.agent_descriptions: dict[str, str] = {}
        self.max_iterations = settings.max_react_iterations

    def register_agent(
        self, name: str, handler: Callable, description: str
    ) -> None:
        """Register an agent with the engine."""
        self.agents[name] = handler
        self.agent_descriptions[name] = description
        logger.info(f"Registered agent: {name}")

    def unregister_agent(self, name: str) -> bool:
        """Unregister an agent from the engine."""
        if name in self.agents:
            del self.agents[name]
            del self.agent_descriptions[name]
            logger.info(f"Unregistered agent: {name}")
            return True
        return False

    def _build_system_prompt(self) -> str:
        """Build the system prompt with available agents."""
        descriptions = "\n".join(
            f"- {name}: {desc}"
            for name, desc in self.agent_descriptions.items()
        )
        return self.SYSTEM_PROMPT.format(agent_descriptions=descriptions)

    def _parse_response(self, response: str) -> ReActStep:
        """Parse the model response into a ReActStep."""
        response = response.strip()

        if "Final Answer:" in response:
            answer = response.split("Final Answer:")[-1].strip()
            return ReActStep(step_type=StepType.FINAL_ANSWER, content=answer)

        if "Action:" in response and "Action Input:" in response:
            # Extract thought if present
            thought = ""
            if "Thought:" in response:
                thought_end = response.find("Action:")
                thought = response[response.find("Thought:") + 8 : thought_end].strip()

            # Extract action
            action_start = response.find("Action:") + 7
            action_end = response.find("Action Input:")
            action_name = response[action_start:action_end].strip()

            # Extract action input
            input_start = response.find("Action Input:") + 13
            # Find the end of the JSON object
            input_str = response[input_start:].strip()

            # Try to parse JSON
            import json

            try:
                # Find JSON object boundaries
                if input_str.startswith("{"):
                    depth = 0
                    end_idx = 0
                    for i, c in enumerate(input_str):
                        if c == "{":
                            depth += 1
                        elif c == "}":
                            depth -= 1
                            if depth == 0:
                                end_idx = i + 1
                                break
                    action_input = json.loads(input_str[:end_idx])
                else:
                    action_input = {}
            except json.JSONDecodeError:
                action_input = {"raw": input_str}

            return ReActStep(
                step_type=StepType.ACTION,
                content=thought,
                action_name=action_name,
                action_input=action_input,
            )

        if "Thought:" in response:
            thought = response.split("Thought:")[-1].strip()
            return ReActStep(step_type=StepType.THOUGHT, content=thought)

        return ReActStep(step_type=StepType.THOUGHT, content=response)

    async def _execute_action(
        self, action_name: str, action_input: dict[str, Any]
    ) -> str:
        """Execute an agent action."""
        if action_name not in self.agents:
            return f"Error: Unknown agent '{action_name}'. Available agents: {list(self.agents.keys())}"

        try:
            handler = self.agents[action_name]
            result = await handler(action_input)
            return str(result)
        except Exception as e:
            logger.error(f"Error executing action {action_name}: {e}")
            return f"Error executing action: {str(e)}"

    async def run(
        self,
        user_input: str,
        on_step: Callable[[ReActStep], None] | None = None,
    ) -> ReActResult:
        """Run the ReAct loop for a user input."""
        steps: list[ReActStep] = []
        messages = []
        system_prompt = self._build_system_prompt()

        # Initial user message
        messages.append({"role": "user", "content": user_input})

        for iteration in range(self.max_iterations):
            logger.info(f"ReAct iteration {iteration + 1}")

            try:
                # Get model response
                response = self.client.messages.create(
                    model=settings.default_model,
                    max_tokens=2048,
                    system=system_prompt,
                    messages=messages,
                )

                response_text = response.content[0].text
                step = self._parse_response(response_text)
                steps.append(step)

                if on_step:
                    on_step(step)

                # Check if we have a final answer
                if step.step_type == StepType.FINAL_ANSWER:
                    return ReActResult(
                        success=True, answer=step.content, steps=steps
                    )

                # Execute action if needed
                if step.step_type == StepType.ACTION and step.action_name:
                    observation = await self._execute_action(
                        step.action_name, step.action_input or {}
                    )

                    observation_step = ReActStep(
                        step_type=StepType.OBSERVATION, content=observation
                    )
                    steps.append(observation_step)

                    if on_step:
                        on_step(observation_step)

                    # Add to messages for next iteration
                    messages.append({"role": "assistant", "content": response_text})
                    messages.append(
                        {
                            "role": "user",
                            "content": f"Observation: {observation}",
                        }
                    )
                else:
                    # Just a thought, continue
                    messages.append({"role": "assistant", "content": response_text})
                    messages.append(
                        {
                            "role": "user",
                            "content": "Please continue with an action or provide the final answer.",
                        }
                    )

            except Exception as e:
                logger.error(f"Error in ReAct loop: {e}")
                return ReActResult(
                    success=False,
                    answer="",
                    steps=steps,
                    error=str(e),
                )

        # Max iterations reached
        return ReActResult(
            success=False,
            answer="Maximum iterations reached without a final answer.",
            steps=steps,
            error="Max iterations exceeded",
        )
