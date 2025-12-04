"""Chat router for handling conversations."""
import logging
import uuid
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.react_engine import ReActEngine, ReActStep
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
        agent_registry.register(agent)
        react_engine.register_agent(agent.name, agent, agent.description)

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

            # Define step callback for streaming
            async def on_step(step: ReActStep):
                await ws_manager.send_react_step(
                    client_id,
                    step.step_type.value,
                    step.content,
                    action_name=step.action_name,
                    action_input=step.action_input,
                )

            # Run ReAct engine
            result = await react_engine.run(message, on_step=on_step)

            # Send final result
            await ws_manager.send_message(
                client_id,
                {
                    "type": "result",
                    "success": result.success,
                    "answer": result.answer,
                    "error": result.error,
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
