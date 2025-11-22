# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

LBS Career Agent v2 is a multi-agent orchestrator system for helping London Business School students with career services. The system uses a main orchestrator (Claude Sonnet 4.5) coordinating 4 specialized sub-agents for resource discovery, job portal operations, networking, and interview preparation.

## Architecture

### Multi-Agent Pattern

**Main Orchestrator (Sonnet 4.5):** Interprets requests, decomposes tasks, delegates to sub-agents, synthesizes results.

**Sub-Agents:**
- **Resource Scout (Haiku)** - Read-only resource lookup from `resources/` directory
- **CareersPlus Agent (Sonnet)** - Job search, applications, events via MCP tools
- **Networking Agent (Sonnet)** - Alumni/student connections
- **Interview Coach (Sonnet)** - Interview preparation and practice

### Tech Stack

- **MCP Server:** Node.js 20+, TypeScript, `@modelcontextprotocol/sdk`
- **Backend (planned):** Python 3.12+, FastAPI, asyncpg
- **Frontend (planned):** Vue 3, Pinia, Tailwind CSS, Vite
- **Database:** PostgreSQL (NeonDB)
- **AI Models:** Claude Sonnet 4.5 (orchestrator), Claude Haiku (fast agents)

## Project Structure

```
├── mcp-server/              # MCP Server with 13 career portal tools
│   ├── src/server.ts        # Main server + tool dispatch
│   ├── src/tools/           # 12 tool implementation files
│   ├── src/data/            # Mock data store + JSON files
│   └── src/utils/           # Filters, rankers, validators
├── resources/               # Career resources library (100+ guides)
│   ├── metadata.json        # Resource index with tags/difficulty
│   └── [category]/          # consulting/, technology/, etc.
├── Example Multi Agent Workflow/  # Working reference implementation
│   └── multi-agent-orchestration/
└── MULTI_AGENT_IMPLEMENTATION_PLAN.md  # Full architecture spec
```

## Build & Development Commands

### MCP Server

```bash
cd mcp-server

npm run dev      # Watch mode with tsx
npm run build    # Compile TypeScript + copy JSON data to dist/
npm start        # Run compiled server
npm test         # Run vitest tests
npm run lint     # TypeScript type checking
```

### Python (when implemented)

```bash
uv run <script.py>                    # Use Astral UV for Python
uv run pytest tests/ -v               # Run tests
uv run apps/orchestrator_db/run_migrations.py  # Database migrations
```

### Frontend (when implemented)

```bash
bun install      # Install dependencies
npm run dev      # Vite dev server
npm run build    # Production build
```

## MCP Server Tools (13 total)

**Job Discovery:** `search_jobs`, `get_job_details`
**Job Actions:** `apply_to_job`, `save_job`, `create_job_alert`
**Applications:** `get_my_applications`, `withdraw_application`, `get_my_saved_jobs`
**Employers:** `search_employers`
**Events:** `search_events`, `register_for_event`
**Networking:** `search_alumni`, `search_students`

Tool implementation pattern in `mcp-server/src/tools/`:
1. Define input interface
2. Get data store instance
3. Apply filters
4. Rank results by relevance
5. Format for user
6. Suggest next actions

## Resource Library

`resources/metadata.json` indexes 100+ career resources with:
- `career_function`: consulting, technology, investment-banking, marketing
- `tags`: searchable keywords
- `difficulty_level`: beginner, intermediate, advanced
- `time_estimate_mins`, `popularity_score`, `quality_rating`

## Environment Variables

```bash
ANTHROPIC_API_KEY=sk-ant-...     # Required
DATABASE_URL=postgresql://...     # Required for database
ORCHESTRATOR_MODEL=claude-sonnet-4-5-20250929  # Default
```

## Development Guidelines

**From reference implementation:**
- Use REAL database/API connections in tests (no mocking)
- Keep Pydantic models in sync with migrations
- Use `uv run` instead of raw `python`
- Actually read entire files before modifying (use `wc -l` for line counts)
- Do NOT commit unless explicitly asked

**TypeScript/MCP patterns:**
- Use `.js` extensions in imports (ESM)
- Return JSON wrapped in MCP content format
- Log to stderr for debugging

## Implementation Status

**CURRENT STATE - What exists:**
- [x] MCP Server - Complete with 13 tools in `mcp-server/`
- [x] Resources library - 100+ guides with `metadata.json`
- [x] Reference implementation - Working example in `Example Multi Agent Workflow/`
- [x] Implementation plan - Full spec in `MULTI_AGENT_IMPLEMENTATION_PLAN.md`

**TO BUILD - Following phases in implementation plan Section 8:**

### Phase 1: Foundation
- [ ] Create project structure (`agent/`, `sub-agents/`, `web-ui/`, `database/`)
- [ ] Set up PostgreSQL database (NeonDB) and run migrations
- [ ] Initialize Vue 3 frontend with Vite, TypeScript, Tailwind, Pinia
- [ ] Set up backend API (FastAPI or Express.js) with WebSocket endpoint

### Phase 2: Sub-Agent Templates
- [ ] Create `sub-agents/resource-scout.md` (SKILL.md template)
- [ ] Create `sub-agents/careersplus.md`
- [ ] Create `sub-agents/networking.md`
- [ ] Create `sub-agents/interview-coach.md`
- [ ] Add `search_alumni` and `search_students` tools to MCP server (if not complete)

### Phase 3: Orchestrator Core
- [ ] Create orchestrator system prompt in `agent/prompts/orchestrator-system.md`
- [ ] Implement agent manager (`agent/src/agent-manager.ts`)
- [ ] Build orchestrator service with streaming responses
- [ ] Implement task tracker backend

### Phase 4: Canvas System
- [ ] Design canvas data model and API endpoints
- [ ] Build canvas UI components (CanvasGrid, CanvasCard, CanvasModal)
- [ ] Integrate sub-agents to auto-save to canvas

### Phase 5: Frontend Integration
- [ ] Build agent sidebar with status indicators
- [ ] Create chat interface with streaming
- [ ] Implement task tracker UI
- [ ] Connect WebSocket for real-time updates

### Phase 6: Testing & Refinement
- [ ] End-to-end workflow testing
- [ ] Edge case handling and error recovery
- [ ] Performance optimization (<3s response target)

### Phase 7: Demo Preparation
- [ ] Create demo scenarios and seed data
- [ ] Deploy to staging (Vercel/Netlify + Railway/Render + NeonDB)

---

## Quick Start for Implementation

1. **Read the implementation plan first**: `MULTI_AGENT_IMPLEMENTATION_PLAN.md` Section 8 for detailed phase tasks
2. **Study the reference**: `Example Multi Agent Workflow/multi-agent-orchestration/` for working patterns
3. **Follow the database schema**: Section 7 of implementation plan has exact SQL
4. **Use prompt engineering guidelines**: Section 9 of implementation plan
5. **Build in order**: Complete each phase before starting the next

---

## Key Implementation Details

### Orchestrator Pattern
The main orchestrator coordinates sub-agents using these tools:
```typescript
spawn_agent(agent_type: string, task: string, context?: object)
check_agent_status(agent_id: string)
get_agent_result(agent_id: string)
add_task(description: string, agent_type?: string)
update_task(task_id: string, status: string)
save_to_canvas(title: string, content: string, type: string)
```

### Sub-Agent Decision Framework
- **Learning/Research** → resource-scout (Haiku, fast)
- **Portal Actions** (jobs, events, applications) → careersplus (Sonnet)
- **People Connections** → networking (Sonnet)
- **Interview Prep** → interview-coach (Sonnet)
- **Multiple intents** → spawn multiple agents in parallel

### Critical Rules
1. **Always confirm before write operations** (apply_to_job, register_for_event, withdraw_application)
2. **Parallel execution** for independent tasks
3. **Never guess** - search or ask if information is needed
4. **Synthesize results** - combine outputs, don't dump raw responses
5. **Track all tasks** in the task tracker with real-time updates

### API Endpoints (to implement)
```
POST /chat              - Send message to orchestrator
GET  /agents            - List active agents
GET  /tasks             - Get all tasks
GET  /canvas            - List canvas items
WS   /ws                - Real-time updates
```

### WebSocket Events
```typescript
{ type: 'agent_spawned', data: { agent_id, agent_type } }
{ type: 'agent_completed', data: { agent_id, result_summary } }
{ type: 'task_updated', data: { task_id, status } }
{ type: 'canvas_item_created', data: { item } }
{ type: 'chat_stream', data: { chunk, is_complete } }
```

---

## Key References

- **Architecture:** `MULTI_AGENT_IMPLEMENTATION_PLAN.md` (1300+ lines - read for full context)
- **Reference impl:** `Example Multi Agent Workflow/multi-agent-orchestration/`
- **Engineering rules:** `Example Multi Agent Workflow/multi-agent-orchestration/CLAUDE.md`
- **Database schema:** Implementation plan Section 7
- **Prompt engineering:** Implementation plan Section 9
- **File structure:** Implementation plan Appendix A
- **Environment variables:** Implementation plan Appendix B