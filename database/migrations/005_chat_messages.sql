-- Migration: 005_chat_messages
-- Description: Create chat messages table

CREATE TABLE IF NOT EXISTS chat_messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    orchestrator_session_id UUID REFERENCES orchestrator_sessions(id) ON DELETE CASCADE,
    sender_type VARCHAR(20) NOT NULL,
    agent_id UUID REFERENCES agents(id) ON DELETE SET NULL,
    message TEXT NOT NULL,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_chat_orchestrator ON chat_messages(orchestrator_session_id);
CREATE INDEX idx_chat_sender ON chat_messages(sender_type);
CREATE INDEX idx_chat_created ON chat_messages(created_at);
