"""
Progress Callback — Real-time logging of task completion to console and DB.

Called after each CrewAI task completes to provide visibility into the pipeline.
"""

import json
import os
from datetime import datetime, timezone

import psycopg2


def on_task_complete(output):
    """Callback fired when a CrewAI task finishes.
    
    Logs the task result to:
    1. Console (for real-time visibility)
    2. PostgreSQL work_logs table (for persistence)
    """
    timestamp = datetime.now(timezone.utc).isoformat()
    task_name = getattr(output, "name", "unknown_task")
    agent_name = getattr(output, "agent", "unknown_agent")

    # Console log
    print(f"\n{'='*60}")
    print(f"✅ TASK COMPLETE: {task_name}")
    print(f"   Agent: {agent_name}")
    print(f"   Time: {timestamp}")
    print(f"   Output preview: {str(output)[:500]}")
    print(f"{'='*60}\n")

    # DB log (best-effort, don't crash if DB is unavailable)
    try:
        db_url = os.getenv("DATABASE_URL")
        if db_url:
            conn = psycopg2.connect(db_url)
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO work_logs (action, details)
                VALUES (%s, %s)
                """,
                (
                    f"task_complete:{task_name}",
                    json.dumps({
                        "agent": str(agent_name),
                        "timestamp": timestamp,
                        "output_preview": str(output)[:1000],
                    }),
                ),
            )
            conn.commit()
            cur.close()
            conn.close()
    except Exception as e:
        print(f"⚠️ Progress callback DB log failed (non-fatal): {e}")
