-- Migration: 001_orchestrator_sessions
-- Description: Create orchestrator sessions table

CREATE TABLE IF NOT EXISTS orchestrator_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    student_id VARCHAR(50) NOT NULL,
    session_id VARCHAR(255),
    status VARCHAR(20) DEFAULT 'active',
    input_tokens BIGINT DEFAULT 0,
    output_tokens BIGINT DEFAULT 0,
    total_cost DECIMAL(10, 6) DEFAULT 0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for querying by student
CREATE INDEX idx_orchestrator_sessions_student ON orchestrator_sessions(student_id);
CREATE INDEX idx_orchestrator_sessions_status ON orchestrator_sessions(status);
