"""Main FastAPI application for LBS Career Agent v2."""

import json
import sys
from contextlib import asynccontextmanager
from typing import Any
from uuid import UUID

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

# Add parent directory to path for imports
sys.path.insert(0, str(__file__).rsplit("/backend", 1)[0])

from backend.config import config
from backend.modules.database import database
from backend.modules.websocket_manager import ws_manager
from backend.modules.orchestrator_service import orchestrator_service
from database.models import (
    CreateCanvasItemRequest,
    CreateSessionRequest,
    CreateTaskRequest,
    SendMessageRequest,
    UpdateCanvasItemRequest,
    UpdateTaskRequest,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown."""
    # Startup
    print("Starting LBS Career Agent v2 backend...")

    # Validate configuration
    errors = config.validate()
    if errors:
        for error in errors:
            print(f"  ✗ {error}")
        print("\nPlease set required environment variables in .env file")
        # Don't exit - allow running without API key for testing

    # Connect to database
    try:
        await database.connect()
        print("  ✓ Connected to PostgreSQL database")
    except Exception as e:
        print(f"  ✗ Failed to connect to database: {e}")
        print("  → Make sure PostgreSQL is running and DATABASE_URL is correct")

    print(f"  ✓ Server ready at http://{config.BACKEND_HOST}:{config.BACKEND_PORT}")

    yield

    # Shutdown
    print("\nShutting down LBS Career Agent v2 backend...")
    await database.disconnect()
    print("  ✓ Database connection closed")


# Create FastAPI app
app = FastAPI(
    title="LBS Career Agent v2",
    description="Multi-agent orchestrator for LBS career services",
    version="2.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        f"http://{config.FRONTEND_HOST}:{config.FRONTEND_PORT}",
        "http://localhost:5175",
        "http://127.0.0.1:5175",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# Health Check
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "lbs-career-agent-v2",
        "version": "2.0.0"
    }


# ============================================================================
# WebSocket Endpoint
# ============================================================================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates."""
    await ws_manager.connect(websocket)
    try:
        while True:
            # Receive and process messages from client
            data = await websocket.receive_text()
            message = json.loads(data)

            # Handle different message types from client
            if message.get("type") == "ping":
                await ws_manager.send_personal(websocket, {"type": "pong"})

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket)


# ============================================================================
# Session Endpoints
# ============================================================================

@app.post("/sessions")
async def create_session(request: CreateSessionRequest):
    """Create a new orchestrator session."""
    session = await database.create_session(
        student_id=request.student_id,
        metadata=request.metadata
    )
    return {"session": session}


@app.get("/sessions/{session_id}")
async def get_session(session_id: UUID):
    """Get an orchestrator session by ID."""
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return {"session": session}


# ============================================================================
# Chat Endpoints
# ============================================================================

@app.post("/sessions/{session_id}/chat")
async def send_message(session_id: UUID, request: SendMessageRequest):
    """Send a message to the orchestrator."""
    # Verify session exists
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Process message through orchestrator
    try:
        response = await orchestrator_service.process_message(
            session_id=session_id,
            user_message=request.message
        )

        return {
            "status": "completed",
            "response": response
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions/{session_id}/chat/history")
async def get_chat_history(session_id: UUID):
    """Get chat history for a session."""
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = await database.get_session_messages(session_id)
    return {"messages": messages}


@app.post("/sessions/{session_id}/plan")
async def plan_request(session_id: UUID, request: SendMessageRequest):
    """Process a planning request - breaks down goals into steps with clarifying questions."""
    from anthropic import Anthropic

    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        client = Anthropic(api_key=config.ANTHROPIC_API_KEY)

        plan_prompt = """You are a career planning assistant for LBS students. The user wants to accomplish a goal.

Your task is to:
1. Break down their goal into clear, actionable steps
2. Identify what information you need to create a better plan
3. Suggest which specialized agents would help with each step

Available agents:
- resource-scout: Find guides, templates, and learning materials
- careersplus: Search jobs, events, applications
- networking: Find alumni/students to connect with
- interview-coach: Interview preparation and practice

Format your response as a clear plan with numbered steps. If you need clarification, ask specific questions.

Keep your response concise and actionable. Use markdown formatting."""

        response = client.messages.create(
            model=config.ORCHESTRATOR_MODEL,
            max_tokens=65536,
            system=plan_prompt,
            messages=[{
                "role": "user",
                "content": request.message
            }]
        )

        plan_text = ""
        for block in response.content:
            if hasattr(block, "text"):
                plan_text += block.text

        return {
            "status": "completed",
            "plan": plan_text,
            "response": plan_text
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Agent Endpoints
# ============================================================================

@app.get("/sessions/{session_id}/agents")
async def get_agents(session_id: UUID):
    """Get all agents for a session."""
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    agents = await database.get_session_agents(session_id)
    return {"agents": agents}


@app.get("/agents/{agent_id}")
async def get_agent(agent_id: UUID):
    """Get an agent by ID."""
    agent = await database.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"agent": agent}


@app.get("/agents/{agent_id}/logs")
async def get_agent_logs(agent_id: UUID):
    """Get all logs for an agent."""
    agent = await database.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")

    logs = await database.get_agent_logs(agent_id)
    return {"logs": logs}


# ============================================================================
# Task Endpoints
# ============================================================================

@app.get("/sessions/{session_id}/tasks")
async def get_tasks(session_id: UUID):
    """Get all tasks for a session."""
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    tasks = await database.get_session_tasks(session_id)
    return {"tasks": tasks}


@app.post("/sessions/{session_id}/tasks")
async def create_task(session_id: UUID, request: CreateTaskRequest):
    """Create a new task."""
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    task = await database.create_task(
        orchestrator_session_id=session_id,
        description=request.description,
        agent_type=request.agent_type
    )

    # Broadcast task creation
    await ws_manager.broadcast_task_created(task)

    return {"task": task}


@app.get("/tasks/{task_id}")
async def get_task(task_id: UUID):
    """Get a task by ID."""
    task = await database.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"task": task}


@app.patch("/tasks/{task_id}")
async def update_task(task_id: UUID, request: UpdateTaskRequest):
    """Update a task."""
    task = await database.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    if request.status:
        await database.update_task_status(
            task_id=task_id,
            status=request.status,
            result_summary=request.result_summary
        )

        # Broadcast task update
        await ws_manager.broadcast_task_updated(str(task_id), request.status)

    return {"status": "updated"}


# ============================================================================
# Canvas Endpoints
# ============================================================================

@app.get("/sessions/{session_id}/canvas")
async def get_canvas_items(session_id: UUID):
    """Get all canvas items for a session."""
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    items = await database.get_session_canvas_items(session_id)
    return {"items": items}


@app.post("/sessions/{session_id}/canvas")
async def create_canvas_item(session_id: UUID, request: CreateCanvasItemRequest):
    """Create a new canvas item."""
    session = await database.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    item = await database.create_canvas_item(
        orchestrator_session_id=session_id,
        title=request.title,
        type=request.type,
        content=request.content,
        tags=request.tags,
        metadata=request.metadata
    )

    # Broadcast canvas item creation
    await ws_manager.broadcast_canvas_item_created(item)

    return {"item": item}


@app.get("/canvas/{item_id}")
async def get_canvas_item(item_id: UUID):
    """Get a canvas item by ID."""
    item = await database.get_canvas_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Canvas item not found")
    return {"item": item}


@app.patch("/canvas/{item_id}")
async def update_canvas_item(item_id: UUID, request: UpdateCanvasItemRequest):
    """Update a canvas item."""
    item = await database.get_canvas_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Canvas item not found")

    await database.update_canvas_item(
        item_id=item_id,
        title=request.title,
        content=request.content,
        tags=request.tags,
        pinned=request.pinned
    )

    # Get updated item and broadcast
    updated_item = await database.get_canvas_item(item_id)
    await ws_manager.broadcast_canvas_item_updated(updated_item)

    return {"item": updated_item}


@app.delete("/canvas/{item_id}")
async def delete_canvas_item(item_id: UUID):
    """Delete a canvas item."""
    item = await database.get_canvas_item(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Canvas item not found")

    await database.delete_canvas_item(item_id)
    return {"status": "deleted"}


# ============================================================================
# File Endpoints (Excel, etc.)
# ============================================================================

@app.get("/files/excel/{filename}")
async def get_excel_file(filename: str):
    """Download an Excel file."""
    from backend.modules.excel_generator import excel_generator
    from pathlib import Path

    file_path = excel_generator.output_dir / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@app.get("/files/excel")
async def list_excel_files():
    """List all generated Excel files."""
    from backend.modules.excel_generator import excel_generator
    files = excel_generator.list_files()
    return {"files": files}


@app.post("/files/excel/generate")
async def generate_excel_file(request: dict):
    """Generate an Excel file from a template type."""
    from backend.modules.excel_generator import excel_generator

    template_type = request.get("template_type", "job_tracker")
    data = request.get("data")

    if template_type == "job_tracker":
        result = excel_generator.create_job_tracker(data)
    elif template_type == "networking_tracker":
        result = excel_generator.create_networking_tracker(data)
    elif template_type == "case_prep_tracker":
        result = excel_generator.create_case_prep_tracker(data)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown template type: {template_type}")

    if not result["success"]:
        raise HTTPException(status_code=500, detail=result.get("error", "Failed to generate file"))

    return result


# ============================================================================
# Run Server
# ============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=config.BACKEND_HOST,
        port=config.BACKEND_PORT,
        reload=True
    )
