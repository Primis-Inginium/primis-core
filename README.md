# 🛰️ Primis-Core

**The brain of Primis-Inginium — AI-powered autonomous software development.**

This repo contains the CrewAI crew, custom tools, database schemas, and coding standards that power our autonomous development pipeline.

## 🏗️ Architecture

```
Requirements → PM Agent → Architect Agent → Developer Agent → Reviewer Agent → Merged PR
```

### The Crew

| Agent | Role | Responsibilities |
|-------|------|-----------------|
| 🎯 **Project Manager** | Orchestrator | Parse requirements, create GitHub issues, track progress |
| 🏛️ **Software Architect** | Designer | Design solutions, define file structure, API contracts |
| 👨‍💻 **Developer** | Implementer | Write code, tests, create PRs |
| 🔍 **Code Reviewer** | Quality Gate | Review PRs, enforce standards, approve/reject |

### Custom Tools

| Tool | Purpose |
|------|---------|
| `GitHubIssueTool` | Create issues with sub-issue linking |
| `GitHubPRTool` | Create, review, and merge PRs |
| `PostgresLogTool` | Log work, tokens, and quality metrics |
| `CodeAnalysisTool` | Auto-detect and run lint + tests |

## 🚀 Quick Start

```bash
# 1. Clone
git clone https://github.com/primis-inginium/primis-core.git
cd primis-core

# 2. Install dependencies
pip install uv
uv sync

# 3. Configure
cp .env.example .env
# Edit .env with your GitHub PAT, Qwen API key, and DB URL

# 4. Initialize database
psql -f db/schema.sql $DATABASE_URL
psql -f db/views.sql $DATABASE_URL

# 5. Run!
# Plan only (parse requirements → create issues):
primis plan --requirements docs/requirements.md --repo owner/repo

# Full pipeline (requirements → code → review):
primis run --requirements docs/requirements.md --repo owner/repo

# Single task (execute one GitHub issue):
primis task --repo owner/repo --issue 42
```

## 📂 Project Structure

```
primis-core/
├── src/primis_core/
│   ├── main.py            # CLI entry point
│   ├── crew.py            # CrewAI crew definitions
│   ├── config/
│   │   ├── agents.yaml    # Agent role configurations
│   │   └── tasks.yaml     # Task definitions
│   ├── tools/             # Custom CrewAI tools
│   │   ├── github_issue_tool.py
│   │   ├── github_pr_tool.py
│   │   ├── postgres_log_tool.py
│   │   └── code_analysis_tool.py
│   └── callbacks/
│       └── progress_callback.py
├── db/
│   ├── schema.sql         # Omniscient Database schema
│   └── views.sql          # Dashboard query views
├── standards/
│   ├── coding-standards.md
│   └── pr-checklist.md
└── tests/
```

## 📊 Omniscient Database

| Table | Purpose |
|-------|---------|
| `projects` | Registered projects with GitHub repo links |
| `agents` | Agent registry with status tracking |
| `tasks` | Task hierarchy (epic → feature → task) |
| `work_logs` | Action-by-action work history |
| `token_usage` | LLM token consumption and costs |
| `quality_metrics` | Code review scores and test results |

### Dashboard Views
- `project_dashboard` — Completion % and cost per project
- `agent_performance` — Tasks completed, quality scores per agent
- `recent_activity` — Live activity feed
- `cost_breakdown` — Token spend by project and model

## License

MIT
