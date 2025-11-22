"""WebSocket manager for real-time client communication."""

import json
from typing import Any

from fastapi import WebSocket


class WebSocketManager:
    """Manages WebSocket connections and broadcasts events to clients."""

    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, data: dict[str, Any]):
        """Broadcast a message to all connected clients."""
        disconnected = []

        for connection in self.active_connections:
            try:
                await connection.send_json(data)
            except Exception as e:
                print(f"WebSocket broadcast error: {e}")
                disconnected.append(connection)

        # Clean up disconnected clients
        for conn in disconnected:
            self.disconnect(conn)

    async def send_personal(self, websocket: WebSocket, data: dict[str, Any]):
        """Send a message to a specific client."""
        try:
            await websocket.send_json(data)
        except Exception:
            self.disconnect(websocket)

    # Broadcast helper methods for specific event types

    async def broadcast_agent_spawned(self, agent_id: str, agent_type: str):
        """Broadcast agent spawned event."""
        await self.broadcast({
            "type": "agent_spawned",
            "data": {"agent_id": agent_id, "agent_type": agent_type}
        })

    async def broadcast_agent_completed(self, agent_id: str, result_summary: str):
        """Broadcast agent completed event."""
        await self.broadcast({
            "type": "agent_completed",
            "data": {"agent_id": agent_id, "result_summary": result_summary}
        })

    async def broadcast_agent_failed(self, agent_id: str, error: str):
        """Broadcast agent failed event."""
        await self.broadcast({
            "type": "agent_failed",
            "data": {"agent_id": agent_id, "error": error}
        })

    async def broadcast_task_created(self, task: dict[str, Any]):
        """Broadcast task created event."""
        await self.broadcast({
            "type": "task_created",
            "data": {"task": task}
        })

    async def broadcast_task_updated(self, task_id: str, status: str):
        """Broadcast task status update event."""
        await self.broadcast({
            "type": "task_updated",
            "data": {"task_id": task_id, "status": status}
        })

    async def broadcast_canvas_item_created(self, item: dict[str, Any]):
        """Broadcast canvas item created event."""
        await self.broadcast({
            "type": "canvas_item_created",
            "data": {"item": item}
        })

    async def broadcast_canvas_item_updated(self, item: dict[str, Any]):
        """Broadcast canvas item updated event."""
        await self.broadcast({
            "type": "canvas_item_updated",
            "data": {"item": item}
        })

    async def broadcast_chat_message(self, sender: str, message: str):
        """Broadcast chat message event."""
        await self.broadcast({
            "type": "chat_message",
            "data": {"sender": sender, "message": message}
        })

    async def broadcast_chat_stream(self, chunk: str, is_complete: bool):
        """Broadcast streaming chat response."""
        await self.broadcast({
            "type": "chat_stream",
            "data": {"chunk": chunk, "is_complete": is_complete}
        })

    async def broadcast_cost_updated(self, agent_id: str, tokens: int, cost: float):
        """Broadcast cost update event."""
        await self.broadcast({
            "type": "cost_updated",
            "data": {"agent_id": agent_id, "tokens": tokens, "cost": cost}
        })

    async def broadcast_thinking(self, thinking: str):
        """Broadcast current thinking/processing status."""
        await self.broadcast({
            "type": "thinking",
            "data": {"thinking": thinking}
        })

    async def broadcast_tool_call(self, tool_name: str, tool_input: dict):
        """Broadcast tool call event."""
        await self.broadcast({
            "type": "tool_call",
            "data": {"tool_name": tool_name, "tool_input": tool_input}
        })

    async def broadcast_agent_progress(self, agent_id: str, step: str, details: str = None):
        """Broadcast agent progress update."""
        await self.broadcast({
            "type": "agent_progress",
            "data": {"agent_id": agent_id, "step": step, "details": details}
        })
        # Also broadcast as thinking so it appears in action history
        await self.broadcast({
            "type": "thinking",
            "data": {"thinking": step}
        })


# Global WebSocket manager instance
ws_manager = WebSocketManager()
