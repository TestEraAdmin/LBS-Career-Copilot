-- Migration: 004_canvas_items
-- Description: Create canvas items table for artifacts

CREATE TABLE IF NOT EXISTS canvas_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    orchestrator_session_id UUID REFERENCES orchestrator_sessions(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    type VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    created_by_agent VARCHAR(50),
    tags TEXT[] DEFAULT '{}',
    pinned BOOLEAN DEFAULT FALSE,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_canvas_orchestrator ON canvas_items(orchestrator_session_id);
CREATE INDEX idx_canvas_type ON canvas_items(type);
CREATE INDEX idx_canvas_pinned ON canvas_items(pinned);
