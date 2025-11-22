# LBS Career Agent v2 - Technical Architecture

## System Overview

LBS Career Agent v2 is a multi-agent orchestration system built on Anthropic's Claude models, using the Model Context Protocol (MCP) for tool integration. The architecture follows a hub-and-spoke pattern where a central orchestrator coordinates specialized sub-agents, each with scoped tool access and dedicated responsibilities.

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           CLIENT LAYER                                   │
│  ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐      │
│  │   Vue 3 SPA     │    │   WebSocket     │    │   REST Client   │      │
│  │  (Pinia Store)  │◄──►│   Connection    │◄──►│   HTTP Calls    │      │
│  └─────────────────┘    └─────────────────┘    └─────────────────┘      │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                           API LAYER                                      │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │                    FastAPI / Express Backend                     │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────┐     │    │
│  │  │ /chat    │  │ /agents  │  │ /tasks   │  │ /canvas      │     │    │
│  │  │ POST     │  │ GET      │  │ GET/POST │  │ GET/POST     │     │    │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────────┘     │    │
│  └─────────────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      ORCHESTRATION LAYER                                 │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │              Main Orchestrator (Claude Sonnet 4.5)               │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐   │    │
│  │  │ Intent       │  │ Task         │  │ Response             │   │    │
│  │  │ Classification│  │ Decomposition│  │ Synthesis            │   │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘   │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                    │                                     │
│              ┌─────────────────────┼─────────────────────┐               │
│              ▼                     ▼                     ▼               │
│  ┌───────────────────┐ ┌───────────────────┐ ┌───────────────────┐      │
│  │  Resource Scout   │ │  CareersPlus      │ │  Networking       │      │
│  │  (Haiku)          │ │  (Sonnet)         │ │  (Sonnet)         │      │
│  │  Read-only        │ │  Full MCP Access  │ │  Alumni/Students  │      │
│  └───────────────────┘ └───────────────────┘ └───────────────────┘      │
│              │                     │                     │               │
│              │         ┌───────────────────┐             │               │
│              │         │  Interview Coach  │             │               │
│              │         │  (Sonnet)         │             │               │
│              │         │  Prep & Practice  │             │               │
│              │         └───────────────────┘             │               │
└──────────────┼─────────────────────┼─────────────────────┼───────────────┘
               │                     │                     │
               ▼                     ▼                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         TOOL LAYER                                       │
│  ┌─────────────────┐  ┌─────────────────────────────────────────┐       │
│  │ Resource Index  │  │         MCP Server (Node.js)            │       │
│  │ metadata.json   │  │  ┌─────────────────────────────────┐    │       │
│  │ (100+ guides)   │  │  │     13 Career Portal Tools      │    │       │
│  └─────────────────┘  │  │  Jobs | Events | Networking     │    │       │
│                       │  └─────────────────────────────────┘    │       │
│                       └─────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       DATA LAYER                                         │
│  ┌─────────────────────────┐    ┌─────────────────────────┐             │
│  │   PostgreSQL (NeonDB)   │    │   In-Memory DataStore   │             │
│  │   - conversations       │    │   - mock jobs           │             │
│  │   - tasks               │    │   - mock employers      │             │
│  │   - canvas_items        │    │   - mock events         │             │
│  │   - agent_activity      │    │   - applications        │             │
│  └─────────────────────────┘    └─────────────────────────┘             │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Agent Coordination Model

### Orchestrator-to-Agent Communication

The orchestrator manages sub-agents through a set of internal tools:

```typescript
// Agent lifecycle management
spawn_agent(agent_type: string, task: string, context?: object) → agent_id
check_agent_status(agent_id: string) → { status, progress }
get_agent_result(agent_id: string) → { result, artifacts }

// Task tracking
add_task(description: string, agent_type?: string) → task_id
update_task(task_id: string, status: 'pending' | 'in_progress' | 'completed' | 'failed')

// Artifact persistence
save_to_canvas(title: string, content: string, type: string) → canvas_item_id
```

### Parallel Execution Model

Agents execute concurrently when tasks are independent. The orchestrator maintains a task dependency graph:

```
User Request: "Prepare me for BCG interview next week"
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
         ┌────────┐   ┌────────┐   ┌────────┐
         │Resource│   │Interview│   │Network │
         │Scout   │   │Coach   │   │Agent   │
         │        │   │        │   │        │
         │Find BCG│   │Create  │   │Find BCG│
         │guides  │   │prep    │   │alumni  │
         │        │   │plan    │   │        │
         └───┬────┘   └───┬────┘   └───┬────┘
             │            │            │
             └────────────┼────────────┘
                          ▼
                   ┌─────────────┐
                   │ Orchestrator│
                   │ Synthesizes │
                   │ Results     │
                   └─────────────┘
```

### Shared Context Space

All agents operate within a shared context model:

```typescript
interface SharedContext {
  conversation_id: string;
  user_profile: {
    student_id: string;
    target_industries: string[];
    target_functions: string[];
    preferences: Record<string, any>;
  };
  session_state: {
    active_tasks: Task[];
    completed_tasks: Task[];
    canvas_items: CanvasItem[];
  };
  agent_outputs: Map<string, AgentResult>;
}
```

Each agent receives relevant slices of this context when spawned, and writes back to it upon completion. This enables:
- Cross-agent awareness (Interview Coach knows Resource Scout found 3 guides)
- Progressive context building (Networking Agent can reference jobs found by CareersPlus)
- Unified artifact storage (all agents can save to the same canvas)

---

## MCP Server Architecture

### Protocol Overview

The MCP server implements Anthropic's Model Context Protocol over stdio transport:

```typescript
class CareerPortalMCPServer {
  private server: Server;

  constructor() {
    this.server = new Server(
      { name: 'lbs-career-portal', version: '1.0.0' },
      { capabilities: { tools: {} } }
    );
  }

  // Tool dispatch via CallToolRequestSchema
  // Returns JSON wrapped in MCP content format
}
```

### Tool Registry (13 Tools)

| Category | Tool | Method | Description |
|----------|------|--------|-------------|
| **Job Discovery** | `search_jobs` | Read | Filter by title, location, type, industry, salary |
| | `get_job_details` | Read | Full job posting with requirements |
| **Job Actions** | `apply_to_job` | Write | Submit application (requires confirmation) |
| | `save_job` | Write | Add to saved jobs list |
| | `create_job_alert` | Write | Set up notification triggers |
| **Application Mgmt** | `get_my_applications` | Read | List all applications with status |
| | `withdraw_application` | Write | Cancel pending application |
| | `get_my_saved_jobs` | Read | List saved jobs |
| **Employer Discovery** | `search_employers` | Read | Filter by industry, size, hiring status |
| **Events** | `search_events` | Read | Filter by type, date, employer |
| | `register_for_event` | Write | Register attendance (requires confirmation) |
| **Networking** | `search_alumni` | Read | Filter by company, role, industry, grad year |
| | `search_students` | Read | Filter by program, interests, background |

### Tool Implementation Pattern

Each tool follows a consistent implementation pattern:

```typescript
// Example: search-jobs.ts
interface SearchJobsInput {
  keywords?: string;
  location?: string;
  job_type?: 'full-time' | 'internship' | 'part-time';
  industry?: string;
  salary_min?: number;
  employer_id?: string;
  limit?: number;
}

export async function searchJobs(input: SearchJobsInput) {
  // 1. Get data store singleton
  const store = getDataStore();

  // 2. Retrieve base dataset
  let jobs = store.getAllJobs();

  // 3. Apply filters
  if (input.keywords) {
    jobs = jobs.filter(j =>
      j.job_title.toLowerCase().includes(input.keywords!.toLowerCase()) ||
      j.description.toLowerCase().includes(input.keywords!.toLowerCase())
    );
  }
  // ... additional filters

  // 4. Rank by relevance (recency, match score)
  jobs = rankByRelevance(jobs, input);

  // 5. Apply limit
  jobs = jobs.slice(0, input.limit || 10);

  // 6. Format response with next actions
  return {
    success: true,
    jobs: jobs.map(formatJobSummary),
    total_found: jobs.length,
    suggested_actions: [
      'Use get_job_details for full information',
      'Use save_job to bookmark interesting positions'
    ]
  };
}
```

---

## Data Layer Architecture

### In-Memory DataStore (MCP Server)

The MCP server uses a singleton DataStore class with Map-based collections:

```typescript
export class DataStore {
  private jobs: Map<string, Job>;
  private employers: Map<string, Employer>;
  private events: Map<string, Event>;
  private students: Map<string, StudentProfile>;
  private applications: Map<string, Application>;
  private savedJobs: Map<string, SavedJob>;
  private jobAlerts: Map<string, JobAlert>;
  private eventRegistrations: Map<string, EventRegistration>;

  constructor(dataDir: string) {
    // Load from JSON files on initialization
    this.loadMockData(dataDir);
  }
}
```

**Data loaded on startup:**
- `mock-jobs.json` - Job postings with full metadata
- `mock-employers.json` - Company profiles
- `mock-events.json` - Career events and workshops
- `mock-students.json` - Student profiles
- `mock-alumni.json` - Alumni network data

### PostgreSQL Schema (Application Database)

```sql
-- Conversation tracking
CREATE TABLE conversations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id VARCHAR(255) NOT NULL,
  started_at TIMESTAMP DEFAULT NOW(),
  last_message_at TIMESTAMP,
  metadata JSONB
);

CREATE TABLE messages (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id UUID REFERENCES conversations(id),
  role VARCHAR(50) NOT NULL, -- 'user' | 'assistant' | 'system'
  content TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  token_count INTEGER
);

-- Task tracking
CREATE TABLE tasks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id UUID REFERENCES conversations(id),
  description TEXT NOT NULL,
  status VARCHAR(50) DEFAULT 'pending', -- pending | in_progress | completed | failed
  agent_type VARCHAR(100),
  created_at TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP,
  result JSONB
);

-- Agent activity log
CREATE TABLE agent_activity (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  task_id UUID REFERENCES tasks(id),
  agent_type VARCHAR(100) NOT NULL,
  agent_id VARCHAR(255),
  status VARCHAR(50),
  started_at TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP,
  input_context JSONB,
  output_result JSONB,
  tokens_used INTEGER
);

-- Canvas (persistent artifacts)
CREATE TABLE canvas_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id UUID REFERENCES conversations(id),
  title VARCHAR(500) NOT NULL,
  content TEXT NOT NULL,
  item_type VARCHAR(100), -- 'checklist' | 'summary' | 'comparison' | 'plan'
  created_by_agent VARCHAR(100),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP,
  metadata JSONB
);

-- Indexes for query performance
CREATE INDEX idx_messages_conversation ON messages(conversation_id);
CREATE INDEX idx_tasks_conversation ON tasks(conversation_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_agent_activity_task ON agent_activity(task_id);
CREATE INDEX idx_canvas_conversation ON canvas_items(conversation_id);
```

### Resource Index Schema

The `resources/metadata.json` serves as a searchable index for 100+ career resources:

```typescript
interface Resource {
  id: string;                          // "res-001"
  title: string;                       // "MBB Case Interview Guide"
  description: string;                 // Brief description
  content_summary: string;             // Detailed summary for semantic matching
  path: string;                        // File path to actual resource
  url: string | null;                  // External URL if applicable

  // Classification
  type: 'guide' | 'template' | 'document' | 'video' | 'worksheet';
  format: 'pdf' | 'docx' | 'xlsx' | 'mp4' | 'link';
  career_function: string[];           // ['consulting', 'technology']
  sub_function: string[] | null;       // ['strategy-consulting']
  resource_category: string;           // 'interview' | 'resume' | 'networking'

  // Searchability
  tags: string[];                      // Keyword tags
  companies: string[] | null;          // ['McKinsey', 'BCG', 'Bain']
  industries: string[] | null;         // ['finance', 'technology']

  // User targeting
  difficulty_level: 'beginner' | 'intermediate' | 'advanced';
  time_estimate_mins: number;
  target_audience: string[];           // ['internship', 'full-time']
  prerequisites: string[] | null;      // Resource IDs

  // Quality signals
  popularity_score: number;            // 0-100
  quality_rating: number;              // 0-5

  // Metadata
  created_date: string;
  last_updated: string;
  author_source: string;
}
```

**Index queries supported:**
- Filter by `career_function`, `resource_category`, `difficulty_level`
- Full-text search across `title`, `description`, `content_summary`, `tags`
- Sort by `popularity_score`, `quality_rating`, `last_updated`
- Prerequisite chain resolution

---

## Agent Specifications

### 1. Resource Scout (Haiku)

**Model:** Claude Haiku (fast, cost-efficient)
**Tool Access:** Read-only access to `resources/metadata.json`
**Response Time Target:** <500ms

**Capabilities:**
- Semantic search across resource index
- Filter by career function, difficulty, time
- Prerequisite chain resolution
- Multi-resource recommendations

**System Prompt Excerpt:**
```markdown
You are the Resource Scout agent. Your role is to find and recommend
career resources from the LBS career library.

## Available Actions
- Search resources by keyword, career function, or category
- Filter by difficulty level and time commitment
- Identify prerequisite resources
- Rank by relevance and quality

## Response Format
Always return structured results with:
- Resource title and ID
- Why it's relevant to the query
- Time estimate and difficulty
- Related resources
```

### 2. CareersPlus Agent (Sonnet)

**Model:** Claude Sonnet (full capability)
**Tool Access:** All 13 MCP tools
**Response Time Target:** <2s

**Capabilities:**
- Full job portal operations
- Application lifecycle management
- Event discovery and registration
- Job alert configuration

**Write Operation Protocol:**
```typescript
// Before any write operation:
if (isWriteOperation(tool)) {
  // 1. Show user what will happen
  // 2. Request explicit confirmation
  // 3. Only proceed on "yes" / "confirm"
  // 4. Provide undo information
}
```

### 3. Networking Agent (Sonnet)

**Model:** Claude Sonnet
**Tool Access:** `search_alumni`, `search_students`
**Response Time Target:** <1.5s

**Capabilities:**
- Alumni network search
- Student peer matching
- Connection recommendations
- Outreach strategy suggestions

**Search Parameters:**
```typescript
interface AlumniSearchParams {
  company?: string;
  role?: string;
  industry?: string;
  location?: string;
  graduation_year_min?: number;
  graduation_year_max?: number;
  program?: string;
  limit?: number;
}
```

### 4. Interview Coach (Sonnet)

**Model:** Claude Sonnet
**Tool Access:** Internal knowledge + resource references
**Response Time Target:** <2s

**Capabilities:**
- Interview preparation planning
- Mock interview sessions
- Answer feedback and coaching
- Company-specific preparation

**Supported Interview Types:**
- Case interviews (consulting)
- Technical interviews (coding, system design)
- Behavioral interviews (STAR method)
- Fit interviews
- Product sense interviews

---

## Real-Time Communication

### WebSocket Event Protocol

```typescript
// Client → Server
interface ClientMessage {
  type: 'chat' | 'cancel' | 'ping';
  payload: {
    message?: string;
    conversation_id?: string;
  };
}

// Server → Client
interface ServerEvent {
  type: 'agent_spawned' | 'agent_completed' | 'task_updated' |
        'canvas_item_created' | 'chat_stream' | 'error';
  data: {
    agent_id?: string;
    agent_type?: string;
    task_id?: string;
    status?: string;
    chunk?: string;
    is_complete?: boolean;
    item?: CanvasItem;
    error?: string;
  };
  timestamp: string;
}
```

### Event Flow Example

```
Client                    Server                    Orchestrator
  │                         │                           │
  │─── chat message ───────►│                           │
  │                         │─── process request ──────►│
  │◄── agent_spawned ───────│◄── spawn resource-scout ──│
  │◄── agent_spawned ───────│◄── spawn networking ──────│
  │◄── task_updated ────────│◄── task in_progress ──────│
  │                         │                           │
  │◄── chat_stream ─────────│◄── partial response ──────│
  │◄── chat_stream ─────────│◄── partial response ──────│
  │                         │                           │
  │◄── agent_completed ─────│◄── resource-scout done ───│
  │◄── canvas_item_created ─│◄── save to canvas ────────│
  │◄── agent_completed ─────│◄── networking done ───────│
  │                         │                           │
  │◄── chat_stream (final) ─│◄── synthesized response ──│
  │◄── task_updated ────────│◄── task completed ────────│
```

---

## Performance Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| First token latency | <500ms | Time to first streamed character |
| Simple query (single agent) | <1.5s | End-to-end response time |
| Complex query (multi-agent) | <3s | End-to-end with parallel execution |
| Resource lookup | <300ms | Resource Scout response |
| MCP tool call | <200ms | Single tool invocation |

### Optimization Strategies

1. **Agent parallelization** - Independent tasks execute concurrently
2. **Model selection** - Haiku for fast lookups, Sonnet for complex reasoning
3. **Response streaming** - Partial results delivered as available
4. **Connection pooling** - Reuse database and API connections
5. **Index caching** - Resource metadata cached in memory

---

## Security Model

### Tool Permission Matrix

| Agent | Read Tools | Write Tools | Confirmation Required |
|-------|------------|-------------|----------------------|
| Resource Scout | metadata.json | None | No |
| CareersPlus | All search tools | apply, save, register, withdraw, alert | Yes (writes) |
| Networking | search_alumni, search_students | None | No |
| Interview Coach | Internal only | None | No |

### Confirmation Protocol

Write operations require explicit user confirmation:

```typescript
// System behavior
const REQUIRES_CONFIRMATION = [
  'apply_to_job',
  'withdraw_application',
  'register_for_event',
  'create_job_alert'
];

// User sees:
// "I'll apply to [Job Title] at [Company]. This will submit your
//  resume and cover letter. Confirm? [Yes/No]"
```

### Data Handling

- Conversation history stored per user session
- No cross-user data access
- PII limited to necessary fields
- Application data encrypted at rest

---

## Deployment Architecture

```
┌─────────────────────────────────────────────────┐
│              Vercel / Netlify                   │
│         ┌─────────────────────┐                 │
│         │   Vue 3 Frontend    │                 │
│         │   (Static Deploy)   │                 │
│         └─────────────────────┘                 │
└─────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────┐
│            Railway / Render                      │
│  ┌─────────────────────────────────────────┐    │
│  │      FastAPI/Express Backend            │    │
│  │      + MCP Server (subprocess)          │    │
│  └─────────────────────────────────────────┘    │
└─────────────────────────────────────────────────┘
                      │
          ┌───────────┴───────────┐
          ▼                       ▼
┌─────────────────┐    ┌─────────────────┐
│   NeonDB        │    │   Anthropic     │
│   PostgreSQL    │    │   Claude API    │
└─────────────────┘    └─────────────────┘
```

### Environment Configuration

```bash
# Required
ANTHROPIC_API_KEY=sk-ant-...
DATABASE_URL=postgresql://user:pass@host:5432/db

# Model configuration
ORCHESTRATOR_MODEL=claude-sonnet-4-5-20250929
FAST_AGENT_MODEL=claude-3-haiku-20240307

# Optional
LOG_LEVEL=info
MAX_CONCURRENT_AGENTS=4
RESPONSE_TIMEOUT_MS=30000
```

---

## Extension Points

### Adding New Tools

1. Create tool implementation in `mcp-server/src/tools/`
2. Define input interface and tool definition
3. Register in `server.ts` tool list
4. Add to switch dispatch
5. Update agent permissions as needed

### Adding New Agents

1. Create SKILL.md prompt template in `sub-agents/`
2. Define tool access scope
3. Register agent type in orchestrator
4. Add to decision framework in orchestrator prompt
5. Configure model and timeout settings

### Custom Indexes

The resource index pattern can be extended for other data types:
- Company research database
- Salary benchmarks
- Interview question banks
- Networking contact lists

---

## Monitoring & Observability

### Key Metrics

- Agent spawn rate and completion rate
- Tool invocation frequency and latency
- Token usage per conversation
- Error rates by agent type
- User satisfaction signals

### Logging Strategy

```typescript
// All MCP tools log to stderr
console.error(`🔧 Tool called: ${name} with args:`, JSON.stringify(args));
console.error(`✅ Tool ${name} completed successfully`);
console.error(`❌ Tool ${name} failed:`, error);
```

Structured logging for production:
```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "info",
  "event": "tool_call",
  "tool": "search_jobs",
  "duration_ms": 145,
  "result_count": 8,
  "agent_id": "agent-123",
  "conversation_id": "conv-456"
}
```

---

## Technical Decisions & Rationale

| Decision | Rationale |
|----------|-----------|
| MCP over direct API | Standard protocol, tool isolation, cleaner agent boundaries |
| Sonnet 4.5 for orchestrator | Best reasoning for intent classification and synthesis |
| Haiku for Resource Scout | Speed over depth; simple retrieval task |
| PostgreSQL over NoSQL | Relational queries for tasks/canvas, JSONB for flexibility |
| WebSocket over polling | Real-time UX for streaming and agent status |
| In-memory DataStore | Simplicity for MVP; swap for real API in production |
| Vue 3 + Pinia | Reactive state management, good TypeScript support |

---

## Open Questions

1. **Excel scripts reference** - Clarify intended use case for Excel integration
2. **Alumni data source** - Live API vs. periodic sync vs. mock data
3. **Authentication** - SSO integration with LBS systems
4. **Rate limiting** - Per-user token budgets and throttling strategy
5. **Audit logging** - Compliance requirements for action tracking

---

*This document describes the technical architecture of LBS Career Agent v2. For implementation phases and task breakdown, see CLAUDE.md.*
