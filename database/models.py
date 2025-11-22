"""Pydantic models for database entities."""

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, field_validator


class OrchestratorSession(BaseModel):
    """Orchestrator session model."""

    id: UUID
    student_id: str
    session_id: Optional[str] = None
    status: Literal["active", "completed", "error"] = "active"
    input_tokens: int = 0
    output_tokens: int = 0
    total_cost: float = 0.0
    metadata: dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime

    @field_validator("total_cost", mode="before")
    @classmethod
    def convert_decimal(cls, v):
        if isinstance(v, Decimal):
            return float(v)
        return v


class Agent(BaseModel):
    """Sub-agent instance model."""

    id: UUID
    orchestrator_session_id: UUID
    agent_type: Literal["resource-scout", "careersplus", "networking", "interview-coach"]
    session_id: Optional[str] = None
    status: Literal["pending", "in_progress", "completed", "failed"] = "pending"
    task_description: Optional[str] = None
    input_tokens: int = 0
    output_tokens: int = 0
    total_cost: float = 0.0
    result_summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    @field_validator("total_cost", mode="before")
    @classmethod
    def convert_decimal(cls, v):
        if isinstance(v, Decimal):
            return float(v)
        return v


class Task(BaseModel):
    """Task tracker item model."""

    id: UUID
    orchestrator_session_id: UUID
    description: str
    status: Literal["pending", "in_progress", "completed", "failed"] = "pending"
    agent_type: Optional[str] = None
    agent_id: Optional[UUID] = None
    parent_task_id: Optional[UUID] = None
    result_summary: Optional[str] = None
    canvas_item_id: Optional[UUID] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class CanvasItem(BaseModel):
    """Canvas artifact model."""

    id: UUID
    orchestrator_session_id: UUID
    title: str
    type: Literal["document", "search_results", "action_log", "checklist", "message_draft"]
    content: str
    created_by_agent: Optional[str] = None
    tags: list[str] = []
    pinned: bool = False
    metadata: dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime


class ChatMessage(BaseModel):
    """Chat message model."""

    id: UUID
    orchestrator_session_id: UUID
    sender_type: Literal["user", "orchestrator", "agent"]
    agent_id: Optional[UUID] = None
    message: str
    metadata: dict[str, Any] = {}
    created_at: datetime


class AgentLog(BaseModel):
    """Agent event log model."""

    id: UUID
    agent_id: UUID
    event_type: str
    event_data: dict[str, Any]
    summary: Optional[str] = None
    created_at: datetime


# Request/Response models for API

class CreateSessionRequest(BaseModel):
    """Request to create a new orchestrator session."""
    student_id: str
    metadata: dict[str, Any] = {}


class SendMessageRequest(BaseModel):
    """Request to send a message to the orchestrator."""
    message: str


class CreateTaskRequest(BaseModel):
    """Request to create a new task."""
    description: str
    agent_type: Optional[str] = None


class UpdateTaskRequest(BaseModel):
    """Request to update a task."""
    status: Optional[str] = None
    result_summary: Optional[str] = None


class CreateCanvasItemRequest(BaseModel):
    """Request to create a canvas item."""
    title: str
    type: str
    content: str
    tags: list[str] = []
    metadata: dict[str, Any] = {}


class UpdateCanvasItemRequest(BaseModel):
    """Request to update a canvas item."""
    title: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[list[str]] = None
    pinned: Optional[bool] = None
