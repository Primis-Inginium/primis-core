"""
GitHub Issue Tool — Creates and manages GitHub issues for CrewAI agents.

Supports creating issues with labels, linking sub-issues, and adding
issues to GitHub Project boards via the GitHub REST API.
"""

import json
import os

import requests
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class CreateIssueInput(BaseModel):
    """Input schema for creating a GitHub issue."""

    repo: str = Field(description="Repository in 'owner/repo' format")
    title: str = Field(description="Issue title")
    body: str = Field(description="Issue body in markdown")
    labels: list[str] = Field(default_factory=list, description="Labels to apply")
    parent_issue: int | None = Field(
        default=None, description="Parent issue number to link as sub-issue"
    )


class GitHubIssueTool(BaseTool):
    """Creates GitHub issues with labels and optional sub-issue linking."""

    name: str = "Create GitHub Issue"
    description: str = (
        "Creates a GitHub issue in the specified repository with labels, "
        "body content, and optional sub-issue linking to a parent issue. "
        "Use this to create epics, features, and task issues."
    )
    args_schema: type[BaseModel] = CreateIssueInput

    def _get_headers(self) -> dict:
        token = os.getenv("GITHUB_PAT")
        if not token:
            raise ValueError("GITHUB_PAT environment variable not set")
        return {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    def _run(
        self,
        repo: str,
        title: str,
        body: str,
        labels: list[str] | None = None,
        parent_issue: int | None = None,
    ) -> str:
        headers = self._get_headers()
        labels = labels or []

        # Create the issue
        resp = requests.post(
            f"https://api.github.com/repos/{repo}/issues",
            headers=headers,
            json={"title": title, "body": body, "labels": labels},
            timeout=30,
        )

        if resp.status_code != 201:
            return f"Error creating issue: {resp.status_code} — {resp.text}"

        issue = resp.json()
        result = f"✅ Created issue #{issue['number']}: {issue['html_url']}"

        # Link as sub-issue if parent specified
        if parent_issue:
            sub_resp = requests.post(
                f"https://api.github.com/repos/{repo}/issues/{parent_issue}/sub_issues",
                headers=headers,
                json={"sub_issue_id": issue["id"]},
                timeout=30,
            )
            if sub_resp.status_code in (200, 201):
                result += f"\n   ↳ Linked as sub-issue of #{parent_issue}"
            else:
                result += f"\n   ⚠️ Sub-issue linking failed: {sub_resp.status_code}"

        return result


class ListIssuesInput(BaseModel):
    """Input schema for listing GitHub issues."""

    repo: str = Field(description="Repository in 'owner/repo' format")
    state: str = Field(default="open", description="Filter: 'open', 'closed', or 'all'")
    labels: str = Field(default="", description="Comma-separated label filter")


class GitHubListIssuesTool(BaseTool):
    """Lists GitHub issues with optional label filtering."""

    name: str = "List GitHub Issues"
    description: str = (
        "Lists issues in a GitHub repository, optionally filtered by state and labels."
    )
    args_schema: type[BaseModel] = ListIssuesInput

    def _run(self, repo: str, state: str = "open", labels: str = "") -> str:
        token = os.getenv("GITHUB_PAT")
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
        }

        params = {"state": state, "per_page": 30}
        if labels:
            params["labels"] = labels

        resp = requests.get(
            f"https://api.github.com/repos/{repo}/issues",
            headers=headers,
            params=params,
            timeout=30,
        )

        if resp.status_code != 200:
            return f"Error: {resp.status_code} — {resp.text}"

        issues = resp.json()
        if not issues:
            return "No issues found matching the criteria."

        lines = [f"Found {len(issues)} issues:\n"]
        for issue in issues:
            labels_str = ", ".join(l["name"] for l in issue.get("labels", []))
            lines.append(
                f"  #{issue['number']} [{labels_str}] {issue['title']}"
            )

        return "\n".join(lines)
