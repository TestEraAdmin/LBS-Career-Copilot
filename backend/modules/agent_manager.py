"""Agent Manager - Handles sub-agent lifecycle and coordination."""

import json
from pathlib import Path
from typing import Any, Optional
from uuid import UUID

from anthropic import Anthropic

from backend.config import config
from backend.modules.database import database
from backend.modules.websocket_manager import ws_manager


class AgentManager:
    """Manages the lifecycle of sub-agents."""

    # Centralized agent configuration (moved from YAML frontmatter)
    AGENT_CONFIG = {
        "resource-scout": {
            "model": "haiku",
            "color": "cyan",
            "tools": ["Read", "Glob", "Grep"]
        },
        "careersplus": {
            "model": "sonnet",
            "color": "green",
            "tools": [
                "mcp__careersplus__search_jobs",
                "mcp__careersplus__get_job_details",
                "mcp__careersplus__apply_to_job",
                "mcp__careersplus__save_job",
                "mcp__careersplus__search_events",
                "mcp__careersplus__register_for_event",
                "mcp__careersplus__get_my_applications",
                "mcp__careersplus__get_my_saved_jobs",
                "mcp__careersplus__create_job_alert",
                "mcp__careersplus__withdraw_application",
                "mcp__careersplus__search_employers"
            ]
        },
        "networking": {
            "model": "sonnet",
            "color": "purple",
            "tools": [
                "mcp__careersplus__search_alumni",
                "mcp__careersplus__search_students",
                "Read", "Glob", "Grep"
            ]
        },
        "interview-coach": {
            "model": "sonnet",
            "color": "orange",
            "tools": ["Read", "Glob", "Grep"]
        },
        "excel-creator": {
            "model": "sonnet",
            "color": "emerald",
            "tools": ["Write", "Bash"]
        }
    }

    def __init__(self):
        self.client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
        self.active_agents: dict[str, dict] = {}
        self.sub_agent_templates = self._load_sub_agent_templates()

    def _load_sub_agent_templates(self) -> dict[str, str]:
        """Load sub-agent system prompts from template files."""
        templates = {}
        sub_agents_dir = Path(__file__).parent.parent.parent / "sub-agents"

        for template_file in sub_agents_dir.glob("*.md"):
            agent_type = template_file.stem
            templates[agent_type] = template_file.read_text()

        return templates

    def get_agent_model(self, agent_type: str) -> str:
        """Get the appropriate model for an agent type from centralized config."""
        agent_config = self.AGENT_CONFIG.get(agent_type, {})
        model_type = agent_config.get("model", "sonnet")

        if model_type == "haiku":
            return config.FAST_MODEL
        return config.DEFAULT_SUBAGENT_MODEL

    def get_agent_config(self, agent_type: str) -> dict:
        """Get full configuration for an agent type."""
        return self.AGENT_CONFIG.get(agent_type, {
            "model": "sonnet",
            "color": "gray",
            "tools": []
        })

    async def spawn_agent(
        self,
        orchestrator_session_id: UUID,
        agent_type: str,
        task: str,
        context: dict = None
    ) -> dict:
        """Spawn a new sub-agent."""

        # Validate agent type
        if agent_type not in self.sub_agent_templates:
            raise ValueError(f"Unknown agent type: {agent_type}")

        # Create agent record in database
        agent = await database.create_agent(
            orchestrator_session_id=orchestrator_session_id,
            agent_type=agent_type,
            task_description=task
        )

        agent_id = str(agent["id"])

        # Store in active agents
        self.active_agents[agent_id] = {
            "agent_type": agent_type,
            "task": task,
            "context": context or {},
            "status": "pending"
        }

        # Update status to in_progress
        await database.update_agent_status(agent["id"], "in_progress")

        # Broadcast agent spawned
        import sys
        print(f"[AGENT] Broadcasting agent_spawned: {agent_id} ({agent_type})", file=sys.stderr, flush=True)
        await ws_manager.broadcast_agent_spawned(agent_id, agent_type)

        return agent

    async def execute_agent(
        self,
        agent_id: str,
        orchestrator_session_id: UUID
    ) -> dict:
        """Execute a spawned agent and get results."""
        import sys
        print(f"[AGENT] execute_agent called for: {agent_id}", file=sys.stderr, flush=True)
        print(f"[AGENT] active_agents keys: {list(self.active_agents.keys())}", file=sys.stderr, flush=True)

        agent_info = self.active_agents.get(agent_id)
        if not agent_info:
            print(f"[AGENT] ERROR: Agent not found in active_agents!", file=sys.stderr, flush=True)
            raise ValueError(f"Agent not found: {agent_id}")

        agent_type = agent_info["agent_type"]
        task = agent_info["task"]
        context = agent_info["context"]

        # Get system prompt from template
        system_prompt = self.sub_agent_templates[agent_type]

        # Build messages with context
        messages = []

        # Add context if provided
        if context:
            context_text = self._format_context(context)
            messages.append({
                "role": "user",
                "content": f"<context>\n{context_text}\n</context>\n\nTask: {task}"
            })
        else:
            messages.append({
                "role": "user",
                "content": task
            })

        # Get appropriate model
        model = self.get_agent_model(agent_type)

        try:
            # Generate nice start message based on agent type
            agent_labels = {
                "resource-scout": "🔍 Resource Scout",
                "careersplus": "💼 CareersPlus",
                "networking": "🤝 Networking",
                "interview-coach": "🎯 Interview Coach",
                "excel-creator": "📊 Excel Creator"
            }
            label = agent_labels.get(agent_type, agent_type)

            # Broadcast that agent is starting with task preview
            task_preview = task[:80] + "..." if len(task) > 80 else task
            print(f"[AGENT] {label} starting: {task_preview}", file=sys.stderr, flush=True)
            await ws_manager.broadcast_agent_progress(
                agent_id,
                f"{label} starting: {task_preview}"
            )

            # Execute the agent with streaming
            result_text = ""
            input_tokens = 0
            output_tokens = 0

            # Set max_tokens based on model limits
            if "haiku" in model:
                max_tokens = 8192
            else:
                max_tokens = 64000  # Sonnet 4.5 limit

            with self.client.messages.stream(
                model=model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=messages
            ) as stream:
                for text in stream.text_stream:
                    result_text += text

                # Get final message for usage stats
                final_message = stream.get_final_message()
                input_tokens = final_message.usage.input_tokens
                output_tokens = final_message.usage.output_tokens

            # Broadcast processing progress
            await ws_manager.broadcast_agent_progress(
                agent_id,
                f"{label} analyzing results..."
            )

            # Special handling for excel-creator: execute the generated Python code
            excel_file_url = None
            excel_filename = None
            if agent_type == "excel-creator" and "```python" in result_text:
                # Create output directory for generated files
                import os
                output_dir = Path(__file__).parent.parent / "outputs" / "excel"
                output_dir.mkdir(parents=True, exist_ok=True)

                # Generate unique filename
                from datetime import datetime
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = output_dir / f"tracker_{timestamp}.xlsx"

                # Helper function for case-insensitive sheet access
                def get_sheet_case_insensitive(workbook, sheet_name):
                    """Get a worksheet by name, case-insensitive."""
                    sheet_name_lower = sheet_name.lower()
                    for name in workbook.sheetnames:
                        if name.lower() == sheet_name_lower:
                            return workbook[name]
                    raise KeyError(f"Worksheet '{sheet_name}' not found. Available sheets: {workbook.sheetnames}")

                def sheet_exists(workbook, sheet_name):
                    """Check if a sheet exists (case-insensitive)."""
                    sheet_name_lower = sheet_name.lower()
                    return any(name.lower() == sheet_name_lower for name in workbook.sheetnames)

                # Retry mechanism for Excel execution
                max_retries = 3
                last_error = None

                for attempt in range(max_retries):
                    try:
                        # Extract Python code from response
                        code_match = result_text.split("```python")[1].split("```")[0]

                        # Prepare the code with the output path
                        exec_code = code_match.strip()

                        # Add the function call if not present
                        if "if __name__" not in exec_code and "create_" in exec_code:
                            # Find the function name
                            import re
                            func_match = re.search(r'def (create_\w+|update_\w+)\(', exec_code)
                            if func_match:
                                func_name = func_match.group(1)
                                exec_code += f'\n\n{func_name}("{output_file}")'

                        # Inject helper functions into execution globals
                        exec_globals = {
                            'get_sheet_case_insensitive': get_sheet_case_insensitive,
                            'sheet_exists': sheet_exists,
                        }

                        # Execute the code
                        exec(exec_code, exec_globals)

                        # Check if file was created
                        if output_file.exists():
                            excel_file_url = f"/files/excel/{output_file.name}"
                            excel_filename = output_file.name
                            result_text = f"✅ **Excel file created successfully!**\n\n📥 **Download**: [{output_file.name}]({excel_file_url})\n\n---\n\n{result_text}"
                            print(f"[AGENT] Excel file created: {output_file}", file=sys.stderr, flush=True)
                            break  # Success - exit retry loop
                        else:
                            raise FileNotFoundError(f"Excel file not created at expected path: {output_file}")

                    except KeyError as e:
                        # Handle sheet name errors (like case sensitivity issues)
                        last_error = e
                        error_msg = str(e)
                        print(f"[AGENT] Excel KeyError (attempt {attempt + 1}/{max_retries}): {error_msg}", file=sys.stderr, flush=True)

                        if attempt < max_retries - 1:
                            # Try to fix common issues in the code
                            if "Worksheet" in error_msg and "does not exist" in error_msg:
                                # Extract the problematic sheet name and try case variations
                                import re
                                sheet_match = re.search(r"Worksheet (\w+) does not exist", error_msg)
                                if sheet_match:
                                    bad_sheet = sheet_match.group(1)
                                    # Replace direct access with helper function
                                    exec_code = exec_code.replace(
                                        f'wb["{bad_sheet}"]',
                                        f'get_sheet_case_insensitive(wb, "{bad_sheet}")'
                                    )
                                    exec_code = exec_code.replace(
                                        f"wb['{bad_sheet}']",
                                        f"get_sheet_case_insensitive(wb, '{bad_sheet}')"
                                    )
                                    print(f"[AGENT] Retrying with case-insensitive sheet access...", file=sys.stderr, flush=True)
                                    continue

                        # Final attempt failed
                        if attempt == max_retries - 1:
                            print(f"[AGENT] All {max_retries} attempts failed for Excel creation", file=sys.stderr, flush=True)
                            result_text = f"⚠️ **Excel file creation failed after {max_retries} attempts**\n\nError: {error_msg}\n\n---\n\n{result_text}"

                    except Exception as e:
                        last_error = e
                        print(f"[AGENT] Error executing Excel code (attempt {attempt + 1}/{max_retries}): {e}", file=sys.stderr, flush=True)
                        import traceback
                        traceback.print_exc(file=sys.stderr)

                        if attempt == max_retries - 1:
                            result_text = f"⚠️ **Excel file creation failed after {max_retries} attempts**\n\nError: {str(e)}\n\n---\n\n{result_text}"

            # Generate executive summary using Haiku (fast)
            summary_response = self.client.messages.create(
                model="claude-3-5-haiku-20241022",
                max_tokens=150,
                system="Generate a brief 1-2 sentence executive summary of this agent's findings. Be specific about numbers, names, and key details. Start with an emoji that matches the content.",
                messages=[{
                    "role": "user",
                    "content": f"Agent type: {agent_type}\nTask: {task}\n\nResult:\n{result_text[:2000]}"
                }]
            )

            executive_summary = ""
            for block in summary_response.content:
                if hasattr(block, "text"):
                    executive_summary += block.text

            # Broadcast the executive summary
            await ws_manager.broadcast_agent_progress(
                agent_id,
                f"✅ {label} completed: {executive_summary}"
            )

            # Calculate costs (include summary generation)
            input_tokens += summary_response.usage.input_tokens
            output_tokens += summary_response.usage.output_tokens

            # Estimate cost (approximate rates)
            if "haiku" in model:
                cost = (input_tokens * 0.00025 + output_tokens * 0.00125) / 1000
            else:
                cost = (input_tokens * 0.003 + output_tokens * 0.015) / 1000

            # Update database
            agent_uuid = UUID(agent_id)
            await database.update_agent_costs(
                agent_uuid, input_tokens, output_tokens, cost
            )
            await database.update_agent_result(agent_uuid, result_text[:500])

            # Update session costs
            await database.update_session_costs(
                orchestrator_session_id, input_tokens, output_tokens, cost
            )

            # Log the completion
            await database.insert_agent_log(
                agent_uuid,
                "completion",
                {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "cost": cost
                },
                f"Completed with {output_tokens} output tokens"
            )

            # Broadcast completion
            await ws_manager.broadcast_agent_completed(agent_id, result_text[:200])
            await ws_manager.broadcast_cost_updated(
                agent_id,
                input_tokens + output_tokens,
                cost
            )

            # Update active agents
            self.active_agents[agent_id]["status"] = "completed"
            self.active_agents[agent_id]["result"] = result_text

            result_data = {
                "agent_id": agent_id,
                "agent_type": agent_type,
                "result": result_text,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cost": cost
            }

            # Include file URL if Excel was created
            if excel_file_url:
                result_data["file_url"] = excel_file_url
                result_data["filename"] = excel_filename

            return result_data

        except Exception as e:
            # Handle errors
            error_msg = str(e)
            import traceback
            print(f"[AGENT] ERROR in {agent_type}: {error_msg}", file=sys.stderr, flush=True)
            traceback.print_exc(file=sys.stderr)

            await database.update_agent_status(UUID(agent_id), "failed")
            await ws_manager.broadcast_agent_failed(agent_id, error_msg)

            self.active_agents[agent_id]["status"] = "failed"
            self.active_agents[agent_id]["error"] = error_msg

            raise

    def _format_context(self, context: dict) -> str:
        """Format context dictionary into readable text."""
        lines = []

        if "student_profile" in context:
            profile = context["student_profile"]
            lines.append("Student Profile:")
            for key, value in profile.items():
                lines.append(f"  - {key}: {value}")

        if "previous_results" in context:
            lines.append("\nPrevious Results:")
            for result in context["previous_results"]:
                lines.append(f"  - {result}")

        if "search_criteria" in context:
            criteria = context["search_criteria"]
            lines.append("\nSearch Criteria:")
            for key, value in criteria.items():
                lines.append(f"  - {key}: {value}")

        return "\n".join(lines)

    async def get_agent_result(self, agent_id: str) -> Optional[dict]:
        """Get the result of a completed agent."""
        agent_info = self.active_agents.get(agent_id)
        if not agent_info:
            return None

        if agent_info["status"] != "completed":
            return None

        return {
            "agent_id": agent_id,
            "agent_type": agent_info["agent_type"],
            "result": agent_info.get("result", ""),
            "status": agent_info["status"]
        }

    def get_active_agents(self) -> list[dict]:
        """Get list of active agents."""
        return [
            {
                "agent_id": agent_id,
                "agent_type": info["agent_type"],
                "task": info["task"],
                "status": info["status"]
            }
            for agent_id, info in self.active_agents.items()
            if info["status"] in ["pending", "in_progress"]
        ]


# Global agent manager instance
agent_manager = AgentManager()
