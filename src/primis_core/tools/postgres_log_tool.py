"""
PostgreSQL Log Tool — Logs agent activity to the Omniscient Database.

Supports logging to work_logs, token_usage, and quality_metrics tables.
"""

import json
import os
from datetime import datetime, timezone

import psycopg2
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class LogWorkInput(BaseModel):
    """Input for logging a work action."""

    task_id: str = Field(description="UUID of the task in the DB")
    agent_id: str = Field(description="UUID of the agent")
    action: str = Field(
        description="Action: 'started', 'committed', 'pr_created', 'reviewed', 'merged', 'failed'"
    )
    details: dict = Field(default_factory=dict, description="Additional JSON details")
    github_pr_url: str | None = Field(default=None, description="PR URL if applicable")


class PostgresLogTool(BaseTool):
    """Logs work actions, token usage, and quality metrics to the Omniscient Database."""

    name: str = "Log to Omniscient Database"
    description: str = (
        "Logs agent actions to the PostgreSQL Omniscient Database. "
        "Use this to record work progress, token consumption, or quality metrics. "
        "Supports tables: work_logs, token_usage, quality_metrics."
    )
    args_schema: type[BaseModel] = LogWorkInput

    def _get_connection(self):
        url = os.getenv("DATABASE_URL")
        if not url:
            raise ValueError("DATABASE_URL environment variable not set")
        return psycopg2.connect(url)

    def _run(
        self,
        task_id: str,
        agent_id: str,
        action: str,
        details: dict | None = None,
        github_pr_url: str | None = None,
    ) -> str:
        details = details or {}

        try:
            conn = self._get_connection()
            cur = conn.cursor()

            cur.execute(
                """
                INSERT INTO work_logs (task_id, agent_id, action, details, github_pr_url)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
                """,
                (task_id, agent_id, action, json.dumps(details), github_pr_url),
            )

            log_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()

            return f"✅ Logged to work_logs: {action} (id: {log_id})"

        except Exception as e:
            return f"❌ DB logging failed: {str(e)}"


class LogTokenUsageInput(BaseModel):
    """Input for logging token usage."""

    agent_id: str = Field(description="UUID of the agent")
    task_id: str = Field(description="UUID of the task")
    model: str = Field(description="Model name, e.g. 'qwen3-coder-plus'")
    prompt_tokens: int = Field(description="Number of prompt tokens used")
    completion_tokens: int = Field(description="Number of completion tokens")
    cost_usd: float = Field(default=0.0, description="Estimated cost in USD")


class PostgresTokenUsageTool(BaseTool):
    """Logs LLM token usage and costs."""

    name: str = "Log Token Usage"
    description: str = (
        "Records token usage and costs for an agent's LLM calls. "
        "Use after each significant LLM interaction to track spend."
    )
    args_schema: type[BaseModel] = LogTokenUsageInput

    def _run(
        self,
        agent_id: str,
        task_id: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        cost_usd: float = 0.0,
    ) -> str:
        try:
            conn = psycopg2.connect(os.getenv("DATABASE_URL"))
            cur = conn.cursor()

            total = prompt_tokens + completion_tokens
            cur.execute(
                """
                INSERT INTO token_usage 
                    (agent_id, task_id, model, prompt_tokens, completion_tokens, total_tokens, cost_usd)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (agent_id, task_id, model, prompt_tokens, completion_tokens, total, cost_usd),
            )

            conn.commit()
            cur.close()
            conn.close()

            return f"✅ Token usage logged: {total} tokens (${cost_usd:.6f})"

        except Exception as e:
            return f"❌ Token logging failed: {str(e)}"


class LogQualityMetricsInput(BaseModel):
    """Input for logging quality metrics."""

    task_id: str = Field(description="UUID of the task")
    pr_url: str = Field(description="Pull request URL")
    tests_passed: bool = Field(description="Whether all tests passed")
    review_score: int = Field(description="Review quality score 1-5")
    lines_changed: int = Field(default=0, description="Total lines added + removed")
    revisions_needed: int = Field(default=0, description="Number of revision rounds needed")


class PostgresQualityMetricsTool(BaseTool):
    """Logs code quality metrics for completed tasks."""

    name: str = "Log Quality Metrics"
    description: str = (
        "Records quality metrics after code review: test results, review score, "
        "lines changed, and revision count. Use after completing a code review."
    )
    args_schema: type[BaseModel] = LogQualityMetricsInput

    def _run(
        self,
        task_id: str,
        pr_url: str,
        tests_passed: bool,
        review_score: int,
        lines_changed: int = 0,
        revisions_needed: int = 0,
    ) -> str:
        try:
            conn = psycopg2.connect(os.getenv("DATABASE_URL"))
            cur = conn.cursor()

            cur.execute(
                """
                INSERT INTO quality_metrics 
                    (task_id, pr_url, tests_passed, review_score, lines_changed, revisions_needed)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (task_id, pr_url, tests_passed, review_score, lines_changed, revisions_needed),
            )

            conn.commit()
            cur.close()
            conn.close()

            return f"✅ Quality metrics logged: score={review_score}/5, tests={'✅' if tests_passed else '❌'}"

        except Exception as e:
            return f"❌ Quality logging failed: {str(e)}"
