"""Chat router for handling conversations."""
import logging
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core import ReActEngine, ReActStep, SimpleCallbacks, Thought, Action, Observation
from app.models.schemas import ChatRequest, ChatResponse, ReActStepResponse
from app.agents.base import agent_registry
from app.agents import WeatherAgent, CalculatorAgent, ReminderAgent, SearchAgent
from app.websocket.manager import ConnectionManager

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize components
ws_manager = ConnectionManager()
react_engine = ReActEngine()

# Register built-in agents
_agents_initialized = False


def _init_agents():
    """Initialize and register built-in agents."""
    global _agents_initialized
    if _agents_initialized:
        return

    agents = [
        WeatherAgent(),
        CalculatorAgent(),
        ReminderAgent(),
        SearchAgent(),
    ]

    for agent in agents:
        # Register in both the global registry and the ReAct engine
        agent_registry.register(agent)
        react_engine.register_agent(agent)

    _agents_initialized = True


_init_agents()


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Process a chat message using ReAct reasoning."""
    logger.info(f"Received chat request: {request.message[:50]}...")

    result = await react_engine.run(request.message)

    steps = [
        ReActStepResponse(
            step_type=step.step_type.value,
            content=step.content,
            action_name=step.action_name,
            action_input=step.action_input,
        )
        for step in result.steps
    ]

    return ChatResponse(
        success=result.success,
        answer=result.answer,
        steps=steps,
        error=result.error,
    )


@router.websocket("/ws/{client_id}")
async def websocket_chat(websocket: WebSocket, client_id: str):
    """WebSocket endpoint for real-time chat with streaming ReAct steps."""
    await ws_manager.connect(websocket, client_id)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message = data.get("message", "")

            if not message:
                await ws_manager.send_message(
                    client_id, {"type": "error", "error": "Empty message"}
                )
                continue

            # Send acknowledgment
            await ws_manager.send_message(
                client_id,
                {"type": "status", "status": "processing", "message": message},
            )

            # Define callbacks for streaming
            async def on_thought(thought: Thought):
                await ws_manager.send_message(
                    client_id,
                    {
                        "type": "react_step",
                        "step_type": "thought",
                        "content": thought.content,
                    },
                )

            async def on_action(action: Action):
                await ws_manager.send_message(
                    client_id,
                    {
                        "type": "react_step",
                        "step_type": "action",
                        "content": f"Calling {action.agent_name}",
                        "action_name": action.agent_name,
                        "action_input": action.input_data,
                    },
                )

            async def on_observation(observation: Observation):
                await ws_manager.send_message(
                    client_id,
                    {
                        "type": "react_step",
                        "step_type": "observation",
                        "content": observation.content,
                        "action_name": observation.agent_name,
                        "success": observation.success,
                    },
                )

            callbacks = SimpleCallbacks(
                on_thought_fn=on_thought,
                on_action_fn=on_action,
                on_observation_fn=on_observation,
            )

            # Run ReAct engine with callbacks
            result = await react_engine.run(message, callbacks=callbacks)

            # Send final result
            await ws_manager.send_message(
                client_id,
                {
                    "type": "result",
                    "success": result.success,
                    "answer": result.answer,
                    "error": result.error,
                    "trace_id": result.trace.trace_id,
                },
            )

    except WebSocketDisconnect:
        await ws_manager.disconnect(client_id)
        logger.info(f"Client {client_id} disconnected")
    except Exception as e:
        logger.error(f"WebSocket error for {client_id}: {e}")
        await ws_manager.disconnect(client_id)


@router.get("/history/{session_id}")
async def get_chat_history(session_id: str):
    """Get chat history for a session (placeholder for future implementation)."""
    # TODO: Implement persistent chat history
    return {"session_id": session_id, "messages": []}


@router.get("/trace/{trace_id}")
async def get_execution_trace(trace_id: str):
    """Get execution trace for debugging (placeholder)."""
    # TODO: Implement trace storage and retrieval
    return {"trace_id": trace_id, "message": "Trace retrieval not implemented yet"}
