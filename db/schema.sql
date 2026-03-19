-- ============================================================
-- Primis-Inginium Omniscient Database — Schema
-- ============================================================
-- Run: psql -f schema.sql <database_url>
-- ============================================================

-- Enable UUID generation
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ── Projects ───────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS projects (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            TEXT NOT NULL,
    github_repo     TEXT NOT NULL UNIQUE,
    github_project_id INTEGER,
    status          TEXT NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active', 'paused', 'completed', 'archived')),
    description     TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Agents ─────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS agents (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            TEXT NOT NULL UNIQUE,
    role            TEXT NOT NULL
                    CHECK (role IN ('pm', 'architect', 'developer', 'reviewer')),
    model           TEXT NOT NULL DEFAULT 'qwen3-coder-plus',
    status          TEXT NOT NULL DEFAULT 'idle'
                    CHECK (status IN ('idle', 'working', 'error', 'offline')),
    current_task_id UUID,
    total_tasks     INTEGER NOT NULL DEFAULT 0,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Tasks ──────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS tasks (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id          UUID REFERENCES projects(id) ON DELETE CASCADE,
    github_issue_number INTEGER,
    github_issue_url    TEXT,
    title               TEXT NOT NULL,
    type                TEXT NOT NULL
                        CHECK (type IN ('epic', 'feature', 'task', 'bug')),
    status              TEXT NOT NULL DEFAULT 'backlog'
                        CHECK (status IN ('backlog', 'assigned', 'in_progress',
                                          'review', 'done', 'failed', 'blocked')),
    assigned_agent_id   UUID REFERENCES agents(id) ON DELETE SET NULL,
    parent_task_id      UUID REFERENCES tasks(id) ON DELETE SET NULL,
    priority            INTEGER NOT NULL DEFAULT 3
                        CHECK (priority BETWEEN 0 AND 3),
    complexity          TEXT
                        CHECK (complexity IN ('S', 'M', 'L', 'XL')),
    actual_duration_ms  BIGINT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at        TIMESTAMPTZ
);

-- ── Work Logs ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS work_logs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id         UUID REFERENCES tasks(id) ON DELETE SET NULL,
    agent_id        UUID REFERENCES agents(id) ON DELETE SET NULL,
    action          TEXT NOT NULL,
    details         JSONB NOT NULL DEFAULT '{}',
    github_pr_url   TEXT,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Token Usage ────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS token_usage (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id            UUID REFERENCES agents(id) ON DELETE SET NULL,
    task_id             UUID REFERENCES tasks(id) ON DELETE SET NULL,
    model               TEXT NOT NULL,
    prompt_tokens       INTEGER NOT NULL DEFAULT 0,
    completion_tokens   INTEGER NOT NULL DEFAULT 0,
    total_tokens        INTEGER NOT NULL DEFAULT 0,
    cost_usd            NUMERIC(10,6) NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Quality Metrics ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS quality_metrics (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    task_id             UUID REFERENCES tasks(id) ON DELETE SET NULL,
    pr_url              TEXT,
    tests_passed        BOOLEAN,
    review_score        INTEGER CHECK (review_score BETWEEN 1 AND 5),
    lines_changed       INTEGER DEFAULT 0,
    revisions_needed    INTEGER DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- ── Indexes ────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_tasks_project ON tasks(project_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_agent ON tasks(assigned_agent_id);
CREATE INDEX IF NOT EXISTS idx_work_logs_task ON work_logs(task_id);
CREATE INDEX IF NOT EXISTS idx_work_logs_agent ON work_logs(agent_id);
CREATE INDEX IF NOT EXISTS idx_token_usage_agent ON token_usage(agent_id);
CREATE INDEX IF NOT EXISTS idx_token_usage_task ON token_usage(task_id);
CREATE INDEX IF NOT EXISTS idx_quality_metrics_task ON quality_metrics(task_id);
