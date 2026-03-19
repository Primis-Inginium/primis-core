-- ============================================================
-- Primis-Inginium — Dashboard Views
-- ============================================================
-- Run after schema.sql: psql -f views.sql <database_url>
-- ============================================================

-- Project progress dashboard
CREATE OR REPLACE VIEW project_dashboard AS
SELECT
    p.id AS project_id,
    p.name AS project,
    p.github_repo,
    p.status AS project_status,
    COUNT(t.id) AS total_tasks,
    COUNT(*) FILTER (WHERE t.status = 'done') AS completed,
    COUNT(*) FILTER (WHERE t.status = 'in_progress') AS in_progress,
    COUNT(*) FILTER (WHERE t.status = 'review') AS in_review,
    COUNT(*) FILTER (WHERE t.status = 'backlog') AS backlog,
    COUNT(*) FILTER (WHERE t.status = 'failed') AS failed,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE t.status = 'done') 
        / NULLIF(COUNT(*), 0), 1
    ) AS completion_pct,
    SUM(tu.cost_usd) AS total_cost_usd,
    p.created_at
FROM projects p
LEFT JOIN tasks t ON t.project_id = p.id
LEFT JOIN token_usage tu ON tu.task_id = t.id
GROUP BY p.id, p.name, p.github_repo, p.status, p.created_at;


-- Agent performance leaderboard
CREATE OR REPLACE VIEW agent_performance AS
SELECT
    a.id AS agent_id,
    a.name AS agent,
    a.role,
    a.status AS current_status,
    COUNT(t.id) FILTER (WHERE t.status = 'done') AS tasks_completed,
    COUNT(t.id) FILTER (WHERE t.status = 'in_progress') AS tasks_active,
    AVG(t.actual_duration_ms)::BIGINT AS avg_duration_ms,
    SUM(tu.total_tokens) AS total_tokens_used,
    SUM(tu.cost_usd) AS total_cost_usd,
    AVG(qm.review_score)::NUMERIC(3,1) AS avg_review_score,
    AVG(qm.revisions_needed)::NUMERIC(3,1) AS avg_revisions
FROM agents a
LEFT JOIN tasks t ON t.assigned_agent_id = a.id
LEFT JOIN token_usage tu ON tu.agent_id = a.id
LEFT JOIN quality_metrics qm ON qm.task_id = t.id
GROUP BY a.id, a.name, a.role, a.status;


-- Recent activity feed
CREATE OR REPLACE VIEW recent_activity AS
SELECT
    wl.created_at,
    a.name AS agent,
    wl.action,
    t.title AS task_title,
    p.name AS project,
    wl.github_pr_url,
    wl.details
FROM work_logs wl
LEFT JOIN agents a ON a.id = wl.agent_id
LEFT JOIN tasks t ON t.id = wl.task_id
LEFT JOIN projects p ON p.id = t.project_id
ORDER BY wl.created_at DESC
LIMIT 100;


-- Cost breakdown by project and model
CREATE OR REPLACE VIEW cost_breakdown AS
SELECT
    p.name AS project,
    tu.model,
    COUNT(*) AS api_calls,
    SUM(tu.prompt_tokens) AS total_prompt_tokens,
    SUM(tu.completion_tokens) AS total_completion_tokens,
    SUM(tu.total_tokens) AS total_tokens,
    SUM(tu.cost_usd) AS total_cost_usd
FROM token_usage tu
LEFT JOIN tasks t ON t.id = tu.task_id
LEFT JOIN projects p ON p.id = t.project_id
GROUP BY p.name, tu.model
ORDER BY total_cost_usd DESC;
