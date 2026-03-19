"""
Primis-Inginium Core — Main Entry Point

Provides CLI commands for running the development crew:
- `primis plan` — Parse requirements and create GitHub issues
- `primis run`  — Full pipeline: requirements → code → review
- `primis task` — Execute a single task from a GitHub issue
"""

import argparse
import sys

from dotenv import load_dotenv

load_dotenv()


def run_planning(requirements: str, repo: str):
    """Run the planning crew: parse requirements → create issues."""
    from primis_core.crew import PlanningCrew

    crew = PlanningCrew().crew()
    result = crew.kickoff(
        inputs={
            "requirements": requirements,
            "repo": repo,
        }
    )
    print("\n📋 Planning complete!")
    print(result)
    return result


def run_full_pipeline(requirements: str, repo: str):
    """Run the full dev crew: requirements → issues → design → code → review."""
    from primis_core.crew import PrimisDevCrew

    crew = PrimisDevCrew().crew()
    result = crew.kickoff(
        inputs={
            "requirements": requirements,
            "repo": repo,
        }
    )
    print("\n🚀 Full pipeline complete!")
    print(result)
    return result


def run_single_task(repo: str, issue_number: int):
    """Run a single task: design → implement → review for one issue."""
    import requests
    import os

    from primis_core.crew import PrimisDevCrew

    # Fetch issue details from GitHub
    token = os.getenv("GITHUB_PAT")
    headers = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    resp = requests.get(
        f"https://api.github.com/repos/{repo}/issues/{issue_number}",
        headers=headers,
        timeout=30,
    )

    if resp.status_code != 200:
        print(f"❌ Failed to fetch issue #{issue_number}: {resp.status_code}")
        sys.exit(1)

    issue = resp.json()

    # Create a crew with just design → implement → review
    dev_crew = PrimisDevCrew()
    from crewai import Crew, Process

    crew = Crew(
        agents=[
            dev_crew.software_architect(),
            dev_crew.developer(),
            dev_crew.code_reviewer(),
        ],
        tasks=[
            dev_crew.design_solution(),
            dev_crew.implement_code(),
            dev_crew.review_code(),
        ],
        process=Process.sequential,
        verbose=True,
        memory=True,
    )

    # Create a slug from the issue title
    slug = issue["title"].lower().replace(" ", "-")[:30]

    result = crew.kickoff(
        inputs={
            "issue_title": issue["title"],
            "issue_description": issue["body"] or "",
            "issue_number": issue_number,
            "acceptance_criteria": issue["body"] or "See issue description",
            "repo": repo,
            "slug": slug,
            "pr_url": "",  # Will be set by developer agent
            "blueprint": "",  # Will be set by architect agent
        }
    )

    print(f"\n🎯 Task #{issue_number} complete!")
    print(result)
    return result


def run():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="primis",
        description="Primis-Inginium — AI-Powered Development Crew",
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # primis plan
    plan_parser = subparsers.add_parser("plan", help="Parse requirements and create GitHub issues")
    plan_parser.add_argument("--requirements", "-r", required=True, help="Requirements text or file path")
    plan_parser.add_argument("--repo", required=True, help="GitHub repo (owner/repo)")

    # primis run
    run_parser = subparsers.add_parser("run", help="Full pipeline: requirements → deployed code")
    run_parser.add_argument("--requirements", "-r", required=True, help="Requirements text or file path")
    run_parser.add_argument("--repo", required=True, help="GitHub repo (owner/repo)")

    # primis task
    task_parser = subparsers.add_parser("task", help="Execute a single task from a GitHub issue")
    task_parser.add_argument("--repo", required=True, help="GitHub repo (owner/repo)")
    task_parser.add_argument("--issue", "-i", type=int, required=True, help="Issue number")

    args = parser.parse_args()

    if args.command == "plan":
        # If --requirements points to a file, read it
        req = args.requirements
        if req.endswith((".md", ".txt")) and __import__("os").path.isfile(req):
            with open(req) as f:
                req = f.read()
        run_planning(req, args.repo)

    elif args.command == "run":
        req = args.requirements
        if req.endswith((".md", ".txt")) and __import__("os").path.isfile(req):
            with open(req) as f:
                req = f.read()
        run_full_pipeline(req, args.repo)

    elif args.command == "task":
        run_single_task(args.repo, args.issue)

    else:
        parser.print_help()


if __name__ == "__main__":
    run()
