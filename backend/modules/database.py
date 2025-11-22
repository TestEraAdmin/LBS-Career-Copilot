"""Database module for PostgreSQL operations using asyncpg."""

import json
from datetime import datetime
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

import asyncpg
from asyncpg import Pool

from backend.config import config


def serialize_row(row: dict) -> dict:
    """Convert database row to JSON-serializable dict."""
    result = {}
    for key, value in row.items():
        if isinstance(value, UUID):
            result[key] = str(value)
        elif isinstance(value, datetime):
            result[key] = value.isoformat()
        elif isinstance(value, Decimal):
            result[key] = float(value)
        else:
            result[key] = value
    return result


class Database:
    """Async PostgreSQL database handler."""

    def __init__(self):
        self.pool: Optional[Pool] = None

    async def connect(self):
        """Create connection pool to PostgreSQL."""
        self.pool = await asyncpg.create_pool(
            config.DATABASE_URL,
            min_size=2,
            max_size=config.DATABASE_POOL_SIZE
        )

    async def disconnect(self):
        """Close the connection pool."""
        if self.pool:
            await self.pool.close()

    # Orchestrator Session operations

    async def create_session(self, student_id: str, metadata: dict = None) -> dict:
        """Create a new orchestrator session."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO orchestrator_sessions (student_id, metadata)
                VALUES ($1, $2)
                RETURNING *
                """,
                student_id,
                json.dumps(metadata or {})
            )
            return serialize_row(dict(row))

    async def get_session(self, session_id: UUID) -> Optional[dict]:
        """Get an orchestrator session by ID."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM orchestrator_sessions WHERE id = $1",
                session_id
            )
            return serialize_row(dict(row)) if row else None

    async def update_session_costs(
        self,
        session_id: UUID,
        input_tokens: int,
        output_tokens: int,
        total_cost: float
    ):
        """Update session token and cost tracking."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE orchestrator_sessions
                SET input_tokens = input_tokens + $2,
                    output_tokens = output_tokens + $3,
                    total_cost = total_cost + $4,
                    updated_at = NOW()
                WHERE id = $1
                """,
                session_id, input_tokens, output_tokens, total_cost
            )

    # Agent operations

    async def create_agent(
        self,
        orchestrator_session_id: UUID,
        agent_type: str,
        task_description: str
    ) -> dict:
        """Create a new sub-agent."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO agents (orchestrator_session_id, agent_type, task_description)
                VALUES ($1, $2, $3)
                RETURNING *
                """,
                orchestrator_session_id, agent_type, task_description
            )
            return serialize_row(dict(row))

    async def get_agent(self, agent_id: UUID) -> Optional[dict]:
        """Get an agent by ID."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM agents WHERE id = $1",
                agent_id
            )
            return serialize_row(dict(row)) if row else None

    async def get_session_agents(self, orchestrator_session_id: UUID) -> list[dict]:
        """Get all agents for a session."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM agents WHERE orchestrator_session_id = $1 ORDER BY created_at",
                orchestrator_session_id
            )
            return [serialize_row(dict(row)) for row in rows]

    async def update_agent_status(self, agent_id: UUID, status: str):
        """Update agent status."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE agents
                SET status = $2, updated_at = NOW()
                WHERE id = $1
                """,
                agent_id, status
            )

    async def update_agent_result(self, agent_id: UUID, result_summary: str):
        """Update agent result summary."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE agents
                SET result_summary = $2, status = 'completed', updated_at = NOW()
                WHERE id = $1
                """,
                agent_id, result_summary
            )

    async def update_agent_costs(
        self,
        agent_id: UUID,
        input_tokens: int,
        output_tokens: int,
        total_cost: float
    ):
        """Update agent token and cost tracking."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                """
                UPDATE agents
                SET input_tokens = input_tokens + $2,
                    output_tokens = output_tokens + $3,
                    total_cost = total_cost + $4,
                    updated_at = NOW()
                WHERE id = $1
                """,
                agent_id, input_tokens, output_tokens, total_cost
            )

    # Task operations

    async def create_task(
        self,
        orchestrator_session_id: UUID,
        description: str,
        agent_type: str = None
    ) -> dict:
        """Create a new task."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO tasks (orchestrator_session_id, description, agent_type)
                VALUES ($1, $2, $3)
                RETURNING *
                """,
                orchestrator_session_id, description, agent_type
            )
            return serialize_row(dict(row))

    async def get_task(self, task_id: UUID) -> Optional[dict]:
        """Get a task by ID."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM tasks WHERE id = $1",
                task_id
            )
            return serialize_row(dict(row)) if row else None

    async def get_session_tasks(self, orchestrator_session_id: UUID) -> list[dict]:
        """Get all tasks for a session."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM tasks WHERE orchestrator_session_id = $1 ORDER BY created_at",
                orchestrator_session_id
            )
            return [serialize_row(dict(row)) for row in rows]

    async def update_task_status(
        self,
        task_id: UUID,
        status: str,
        result_summary: str = None
    ):
        """Update task status and optionally result summary."""
        async with self.pool.acquire() as conn:
            if status == "in_progress":
                await conn.execute(
                    """
                    UPDATE tasks
                    SET status = $2, started_at = NOW()
                    WHERE id = $1
                    """,
                    task_id, status
                )
            elif status == "completed":
                await conn.execute(
                    """
                    UPDATE tasks
                    SET status = $2, result_summary = $3, completed_at = NOW()
                    WHERE id = $1
                    """,
                    task_id, status, result_summary
                )
            else:
                await conn.execute(
                    """
                    UPDATE tasks
                    SET status = $2
                    WHERE id = $1
                    """,
                    task_id, status
                )

    async def link_task_to_agent(self, task_id: UUID, agent_id: UUID):
        """Link a task to an agent."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE tasks SET agent_id = $2 WHERE id = $1",
                task_id, agent_id
            )

    async def link_task_to_canvas(self, task_id: UUID, canvas_item_id: UUID):
        """Link a task to a canvas item."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "UPDATE tasks SET canvas_item_id = $2 WHERE id = $1",
                task_id, canvas_item_id
            )

    # Canvas operations

    async def create_canvas_item(
        self,
        orchestrator_session_id: UUID,
        title: str,
        type: str,
        content: str,
        created_by_agent: str = None,
        tags: list[str] = None,
        metadata: dict = None
    ) -> dict:
        """Create a new canvas item."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO canvas_items
                (orchestrator_session_id, title, type, content, created_by_agent, tags, metadata)
                VALUES ($1, $2, $3, $4, $5, $6, $7)
                RETURNING *
                """,
                orchestrator_session_id, title, type, content,
                created_by_agent, tags or [], json.dumps(metadata or {})
            )
            return serialize_row(dict(row))

    async def get_canvas_item(self, item_id: UUID) -> Optional[dict]:
        """Get a canvas item by ID."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM canvas_items WHERE id = $1",
                item_id
            )
            return serialize_row(dict(row)) if row else None

    async def get_session_canvas_items(self, orchestrator_session_id: UUID) -> list[dict]:
        """Get all canvas items for a session."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM canvas_items
                WHERE orchestrator_session_id = $1
                ORDER BY pinned DESC, created_at DESC
                """,
                orchestrator_session_id
            )
            return [serialize_row(dict(row)) for row in rows]

    async def update_canvas_item(
        self,
        item_id: UUID,
        title: str = None,
        content: str = None,
        tags: list[str] = None,
        pinned: bool = None
    ):
        """Update a canvas item."""
        updates = []
        params = [item_id]
        param_idx = 2

        if title is not None:
            updates.append(f"title = ${param_idx}")
            params.append(title)
            param_idx += 1

        if content is not None:
            updates.append(f"content = ${param_idx}")
            params.append(content)
            param_idx += 1

        if tags is not None:
            updates.append(f"tags = ${param_idx}")
            params.append(tags)
            param_idx += 1

        if pinned is not None:
            updates.append(f"pinned = ${param_idx}")
            params.append(pinned)
            param_idx += 1

        if updates:
            updates.append("updated_at = NOW()")
            query = f"UPDATE canvas_items SET {', '.join(updates)} WHERE id = $1"
            async with self.pool.acquire() as conn:
                await conn.execute(query, *params)

    async def delete_canvas_item(self, item_id: UUID):
        """Delete a canvas item."""
        async with self.pool.acquire() as conn:
            await conn.execute(
                "DELETE FROM canvas_items WHERE id = $1",
                item_id
            )

    # Chat message operations

    async def insert_chat_message(
        self,
        orchestrator_session_id: UUID,
        sender_type: str,
        message: str,
        agent_id: UUID = None,
        metadata: dict = None
    ) -> dict:
        """Insert a chat message."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO chat_messages
                (orchestrator_session_id, sender_type, message, agent_id, metadata)
                VALUES ($1, $2, $3, $4, $5)
                RETURNING *
                """,
                orchestrator_session_id, sender_type, message,
                agent_id, json.dumps(metadata or {})
            )
            return serialize_row(dict(row))

    async def get_session_messages(self, orchestrator_session_id: UUID) -> list[dict]:
        """Get all chat messages for a session."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                """
                SELECT * FROM chat_messages
                WHERE orchestrator_session_id = $1
                ORDER BY created_at
                """,
                orchestrator_session_id
            )
            return [serialize_row(dict(row)) for row in rows]

    # Agent log operations

    async def insert_agent_log(
        self,
        agent_id: UUID,
        event_type: str,
        event_data: dict,
        summary: str = None
    ) -> dict:
        """Insert an agent event log."""
        async with self.pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO agent_logs (agent_id, event_type, event_data, summary)
                VALUES ($1, $2, $3, $4)
                RETURNING *
                """,
                agent_id, event_type, json.dumps(event_data), summary
            )
            return serialize_row(dict(row))

    async def get_agent_logs(self, agent_id: UUID) -> list[dict]:
        """Get all logs for an agent."""
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT * FROM agent_logs WHERE agent_id = $1 ORDER BY created_at",
                agent_id
            )
            return [serialize_row(dict(row)) for row in rows]


# Global database instance
database = Database()
