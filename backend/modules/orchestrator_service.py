"""Orchestrator Service - Main coordination logic for the multi-agent system.

Updated: 2025-11-21 - Improved prompt with explicit tool call examples.
"""

import json
from pathlib import Path
from typing import Any
from uuid import UUID

from anthropic import Anthropic

from backend.config import config
from backend.modules.agent_manager import agent_manager
from backend.modules.database import database
from backend.modules.websocket_manager import ws_manager


class OrchestratorService:
    """Main orchestrator that coordinates sub-agents and handles user interaction."""

    def __init__(self):
        self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.system_prompt = self._load_system_prompt()
        self.conversation_history: dict[str, list] = {}

    def _load_system_prompt(self) -> str:
        """Load the orchestrator system prompt."""
        prompt_path = Path(config.ORCHESTRATOR_SYSTEM_PROMPT_PATH)
        if prompt_path.exists():
            return prompt_path.read_text()

        # Fallback to default location
        default_path = Path(__file__).parent.parent / "prompts" / "orchestrator-system.md"
        if default_path.exists():
            return default_path.read_text()

        return "You are the LBS Career Advisor, helping students with career guidance."

    def _get_tools(self) -> list[dict]:
        """Get the tool definitions for the orchestrator."""
        return [
            {
                "name": "spawn_agent",
                "description": "Spawn a specialized sub-agent to handle a specific task. The agent will execute the task and return results.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "agent_type": {
                            "type": "string",
                            "enum": ["resource-scout", "careersplus", "networking", "interview-coach", "excel-creator"],
                            "description": "The type of sub-agent to spawn"
                        },
                        "task": {
                            "type": "string",
                            "description": "Clear description of the task for the agent to perform"
                        },
                        "context": {
                            "type": "object",
                            "description": "Optional context to provide to the agent (student profile, search criteria, etc.)",
                            "properties": {
                                "student_profile": {
                                    "type": "object",
                                    "description": "Student's career profile"
                                },
                                "search_criteria": {
                                    "type": "object",
                                    "description": "Specific search parameters"
                                },
                                "previous_results": {
                                    "type": "array",
                                    "items": {"type": "string"},
                                    "description": "Relevant results from previous interactions"
                                }
                            }
                        }
                    },
                    "required": ["agent_type", "task"]
                }
            },
            {
                "name": "add_task",
                "description": "Add a task to the task tracker for visibility",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "description": {
                            "type": "string",
                            "description": "Description of the task"
                        },
                        "agent_type": {
                            "type": "string",
                            "description": "Optional agent type that will handle this task"
                        }
                    },
                    "required": ["description"]
                }
            },
            {
                "name": "update_task",
                "description": "Update the status of a task",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "task_id": {
                            "type": "string",
                            "description": "The ID of the task to update"
                        },
                        "status": {
                            "type": "string",
                            "enum": ["pending", "in_progress", "completed", "failed"],
                            "description": "New status for the task"
                        },
                        "result_summary": {
                            "type": "string",
                            "description": "Optional summary of the task result"
                        }
                    },
                    "required": ["task_id", "status"]
                }
            },
            {
                "name": "save_to_canvas",
                "description": "Save an artifact to the canvas for the student to reference",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Title for the canvas item"
                        },
                        "content": {
                            "type": "string",
                            "description": "The content to save"
                        },
                        "type": {
                            "type": "string",
                            "enum": ["document", "search_results", "action_log", "checklist", "message_draft"],
                            "description": "Type of canvas item"
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags for organizing the item"
                        }
                    },
                    "required": ["title", "content", "type"]
                }
            }
        ]

    async def process_message(
        self,
        session_id: UUID,
        user_message: str
    ) -> str:
        """Process a user message and return the orchestrator's response."""

        # Initialize conversation history for session
        session_key = str(session_id)
        if session_key not in self.conversation_history:
            self.conversation_history[session_key] = []

        # Add user message to history
        self.conversation_history[session_key].append({
            "role": "user",
            "content": user_message
        })

        # Store user message in database
        await database.insert_chat_message(
            orchestrator_session_id=session_id,
            sender_type="user",
            message=user_message
        )

        # Broadcast typing indicator
        await ws_manager.broadcast_chat_stream("", False)

        # Phase 1: Planning with extended thinking
        plan = await self._generate_plan(session_id, session_key)

        # Phase 2: Execute with orchestrator
        response_text = await self._run_orchestrator(session_id, session_key, plan)

        # Add assistant response to history
        self.conversation_history[session_key].append({
            "role": "assistant",
            "content": response_text
        })

        # Store response in database
        await database.insert_chat_message(
            orchestrator_session_id=session_id,
            sender_type="orchestrator",
            message=response_text
        )

        # Broadcast complete
        await ws_manager.broadcast_chat_stream(response_text, True)
        await ws_manager.broadcast_chat_message("orchestrator", response_text)

        return response_text

    async def _generate_plan(self, session_id: UUID, session_key: str) -> str:
        """Generate a plan using extended thinking."""
        import sys

        messages = self.conversation_history[session_key].copy()

        # Planning prompt
        planning_system = """You are a career advisor planner for LBS students. Analyze the user's request and create an execution plan.

Available agents:
- resource-scout: Find guides, templates, learning materials (fast, uses Haiku)
- careersplus: Search jobs, events, applications on the career portal
- networking: Find alumni/students to connect with
- interview-coach: Interview preparation and practice
- excel-creator: Create spreadsheets and trackers

Output a structured plan in this format:

## Understanding
[1-2 sentences on what the user needs]

## Approach
[Your strategy to help them]

## Tasks
1. [Agent: agent-type] Task description
2. [Agent: agent-type] Task description
...

Keep it concise but comprehensive."""

        print(f"[PLAN] Generating plan with extended thinking...", file=sys.stderr, flush=True)
        await ws_manager.broadcast_thinking("🧠 Analyzing your request...")

        try:
            response = self.client.messages.create(
                model=config.ORCHESTRATOR_MODEL,
                max_tokens=16000,
                thinking={
                    "type": "enabled",
                    "budget_tokens": 8000
                },
                system=planning_system,
                messages=messages
            )

            # Extract thinking and plan
            thinking_text = ""
            plan_text = ""

            for block in response.content:
                if hasattr(block, "thinking"):
                    thinking_text = block.thinking
                elif hasattr(block, "text"):
                    plan_text += block.text

            # Broadcast the thinking summary (first 500 chars)
            if thinking_text:
                summary = thinking_text[:500] + "..." if len(thinking_text) > 500 else thinking_text
                await ws_manager.broadcast_thinking(f"💭 {summary}")
                print(f"[PLAN] Thinking: {summary[:200]}...", file=sys.stderr, flush=True)

            # Broadcast the plan
            if plan_text:
                await ws_manager.broadcast_thinking(f"📋 Plan generated")
                print(f"[PLAN] Plan:\n{plan_text[:500]}", file=sys.stderr, flush=True)

            # Update costs
            await database.update_session_costs(
                session_id,
                response.usage.input_tokens,
                response.usage.output_tokens,
                self._calculate_cost(response.usage.input_tokens, response.usage.output_tokens)
            )

            return plan_text

        except Exception as e:
            print(f"[PLAN] Error: {e}", file=sys.stderr, flush=True)
            # Fall back to no plan if extended thinking fails
            return ""

    async def _run_orchestrator(self, session_id: UUID, session_key: str, plan: str = "") -> str:
        """Run the orchestrator agent with tool use."""

        messages = self.conversation_history[session_key].copy()
        tools = self._get_tools()

        import sys

        # Keep running until we get a final response
        while True:
            print(f"[ORCH] Calling Claude with {len(messages)} messages", file=sys.stderr, flush=True)

            # Broadcast thinking status
            await ws_manager.broadcast_thinking("⚡ Executing...")

            response = self.client.messages.create(
                model=config.ORCHESTRATOR_MODEL,
                max_tokens=16384,
                system=self.system_prompt,
                tools=tools,
                messages=messages
            )

            print(f"[ORCH] Stop reason: {response.stop_reason}", file=sys.stderr, flush=True)
            print(f"[ORCH] Content blocks: {len(response.content)}", file=sys.stderr, flush=True)

            # Update session costs
            await database.update_session_costs(
                session_id,
                response.usage.input_tokens,
                response.usage.output_tokens,
                self._calculate_cost(response.usage.input_tokens, response.usage.output_tokens)
            )

            # Check stop reason
            if response.stop_reason == "end_turn":
                # Extract final text response
                result_text = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        result_text += block.text
                return result_text

            elif response.stop_reason == "tool_use":
                # Process tool calls
                assistant_content = response.content
                messages.append({
                    "role": "assistant",
                    "content": assistant_content
                })

                # Execute each tool call
                tool_results = []
                for block in response.content:
                    if block.type == "tool_use":
                        result = await self._execute_tool(
                            session_id,
                            block.name,
                            block.input,
                            block.id
                        )
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result)
                        })

                # Add tool results to messages
                messages.append({
                    "role": "user",
                    "content": tool_results
                })

            else:
                # Unexpected stop reason
                return "I encountered an unexpected situation. Please try again."

    def _get_action_description(self, tool_name: str, tool_input: dict) -> str:
        """Generate a user-friendly description of the tool action."""
        if tool_name == "spawn_agent":
            agent_type = tool_input.get("agent_type", "")
            task = tool_input.get("task", "")[:100]
            agent_labels = {
                "resource-scout": "🔍 Searching resources",
                "careersplus": "💼 Searching jobs & events",
                "networking": "🤝 Finding connections",
                "interview-coach": "🎯 Preparing interview help",
                "excel-creator": "📊 Creating spreadsheet"
            }
            label = agent_labels.get(agent_type, f"🤖 Running {agent_type}")
            return f"{label}: {task}"

        elif tool_name == "add_task":
            desc = tool_input.get("description", "")[:80]
            return f"📋 Adding task: {desc}"

        elif tool_name == "update_task":
            status = tool_input.get("status", "")
            summary = tool_input.get("result_summary", "")[:60]
            if status == "completed":
                return f"✅ Task completed: {summary}"
            return f"🔄 Updating task: {summary}"

        elif tool_name == "save_to_canvas":
            title = tool_input.get("title", "")
            return f"💾 Saving to canvas: {title}"

        return f"⚙️ {tool_name}"

    async def _execute_tool(
        self,
        session_id: UUID,
        tool_name: str,
        tool_input: dict,
        tool_id: str
    ) -> dict:
        """Execute a tool and return the result."""
        import sys
        print(f"[TOOL] Executing: {tool_name}", file=sys.stderr, flush=True)
        print(f"[TOOL] Input: {tool_input}", file=sys.stderr, flush=True)

        # Generate and broadcast user-friendly action description
        action_desc = self._get_action_description(tool_name, tool_input)
        await ws_manager.broadcast_thinking(action_desc)

        # Also broadcast the raw tool call
        await ws_manager.broadcast_tool_call(tool_name, tool_input)

        try:
            if tool_name == "spawn_agent":
                return await self._handle_spawn_agent(session_id, tool_input)

            elif tool_name == "add_task":
                return await self._handle_add_task(session_id, tool_input)

            elif tool_name == "update_task":
                return await self._handle_update_task(tool_input)

            elif tool_name == "save_to_canvas":
                return await self._handle_save_to_canvas(session_id, tool_input)

            else:
                return {"error": f"Unknown tool: {tool_name}"}

        except Exception as e:
            return {"error": str(e)}

    async def _handle_spawn_agent(self, session_id: UUID, tool_input: dict) -> dict:
        """Handle spawn_agent tool call."""

        agent_type = tool_input["agent_type"]
        task = tool_input["task"]
        context = tool_input.get("context", {})

        # Spawn the agent
        agent = await agent_manager.spawn_agent(
            orchestrator_session_id=session_id,
            agent_type=agent_type,
            task=task,
            context=context
        )

        agent_id = str(agent["id"])

        # Execute the agent
        result = await agent_manager.execute_agent(agent_id, session_id)

        # Auto-save Excel files to canvas
        if agent_type == "excel-creator" and result.get("file_url"):
            file_url = result["file_url"]
            filename = result.get("filename", "spreadsheet.xlsx")

            # Create canvas item for the Excel file
            canvas_content = f'{{"file_url": "{file_url}", "filename": "{filename}"}}'

            item = await database.create_canvas_item(
                orchestrator_session_id=session_id,
                title=filename,
                type="excel_file",
                content=canvas_content,
                created_by_agent="excel-creator",
                tags=["excel", "tracker", "spreadsheet"]
            )

            await ws_manager.broadcast_canvas_item_created(item)

            import sys
            print(f"[ORCH] Auto-saved Excel file to canvas: {filename}", file=sys.stderr, flush=True)

        return {
            "status": "completed",
            "agent_id": agent_id,
            "agent_type": agent_type,
            "result": result["result"],
            "tokens_used": result["input_tokens"] + result["output_tokens"],
            "cost": result["cost"],
            "file_url": result.get("file_url"),
            "filename": result.get("filename")
        }

    async def _handle_add_task(self, session_id: UUID, tool_input: dict) -> dict:
        """Handle add_task tool call."""

        description = tool_input["description"]
        agent_type = tool_input.get("agent_type")

        task = await database.create_task(
            orchestrator_session_id=session_id,
            description=description,
            agent_type=agent_type
        )

        await ws_manager.broadcast_task_created(task)

        return {
            "status": "created",
            "task_id": str(task["id"]),
            "description": description
        }

    async def _handle_update_task(self, tool_input: dict) -> dict:
        """Handle update_task tool call."""

        task_id = UUID(tool_input["task_id"])
        status = tool_input["status"]
        result_summary = tool_input.get("result_summary")

        await database.update_task_status(task_id, status, result_summary)
        await ws_manager.broadcast_task_updated(str(task_id), status)

        return {
            "status": "updated",
            "task_id": str(task_id),
            "new_status": status
        }

    async def _handle_save_to_canvas(self, session_id: UUID, tool_input: dict) -> dict:
        """Handle save_to_canvas tool call."""

        title = tool_input["title"]
        content = tool_input["content"]
        item_type = tool_input.get("type", "document")  # Default to document if not specified
        tags = tool_input.get("tags", [])

        item = await database.create_canvas_item(
            orchestrator_session_id=session_id,
            title=title,
            type=item_type,
            content=content,
            created_by_agent="orchestrator",
            tags=tags
        )

        await ws_manager.broadcast_canvas_item_created(item)

        return {
            "status": "saved",
            "item_id": str(item["id"]),
            "title": title,
            "type": item_type
        }

    def _calculate_cost(self, input_tokens: int, output_tokens: int) -> float:
        """Calculate cost for orchestrator usage."""
        # Sonnet 4.5 pricing (approximate)
        return (input_tokens * 0.003 + output_tokens * 0.015) / 1000


# Global orchestrator service instance
orchestrator_service = OrchestratorService()
