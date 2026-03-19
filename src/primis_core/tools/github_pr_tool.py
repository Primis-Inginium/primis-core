"""
GitHub PR Tool — Creates and manages pull requests for CrewAI agents.

Supports creating PRs, posting review comments, and merging PRs
via the GitHub REST API.
"""

import os

import requests
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class CreatePRInput(BaseModel):
    """Input schema for creating a pull request."""

    repo: str = Field(description="Repository in 'owner/repo' format")
    title: str = Field(description="PR title")
    body: str = Field(description="PR description in markdown")
    head: str = Field(description="Source branch name")
    base: str = Field(default="main", description="Target branch name")
    issue_number: int | None = Field(
        default=None, description="Issue number to link (adds 'Closes #N')"
    )


class GitHubPRTool(BaseTool):
    """Creates pull requests and links them to issues."""

    name: str = "Create Pull Request"
    description: str = (
        "Creates a GitHub pull request from a feature branch to the base branch, "
        "optionally linking it to a GitHub issue. Use after implementing code changes."
    )
    args_schema: type[BaseModel] = CreatePRInput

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
        head: str,
        base: str = "main",
        issue_number: int | None = None,
    ) -> str:
        headers = self._get_headers()

        # Append issue close reference to body
        if issue_number:
            body = f"{body}\n\nCloses #{issue_number}"

        resp = requests.post(
            f"https://api.github.com/repos/{repo}/pulls",
            headers=headers,
            json={
                "title": title,
                "body": body,
                "head": head,
                "base": base,
            },
            timeout=30,
        )

        if resp.status_code != 201:
            return f"Error creating PR: {resp.status_code} — {resp.text}"

        pr = resp.json()
        return f"✅ Created PR #{pr['number']}: {pr['html_url']}"


class ReviewPRInput(BaseModel):
    """Input schema for reviewing a pull request."""

    repo: str = Field(description="Repository in 'owner/repo' format")
    pr_number: int = Field(description="Pull request number")
    event: str = Field(
        description="Review action: 'APPROVE', 'REQUEST_CHANGES', or 'COMMENT'"
    )
    body: str = Field(description="Review comment body")


class GitHubReviewPRTool(BaseTool):
    """Reviews a pull request with approve, request changes, or comment."""

    name: str = "Review Pull Request"
    description: str = (
        "Submits a review on a GitHub pull request. Can APPROVE, REQUEST_CHANGES, "
        "or leave a COMMENT. Use after reading the PR diff."
    )
    args_schema: type[BaseModel] = ReviewPRInput

    def _run(
        self,
        repo: str,
        pr_number: int,
        event: str,
        body: str,
    ) -> str:
        token = os.getenv("GITHUB_PAT")
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
        }

        resp = requests.post(
            f"https://api.github.com/repos/{repo}/pulls/{pr_number}/reviews",
            headers=headers,
            json={"event": event.upper(), "body": body},
            timeout=30,
        )

        if resp.status_code != 200:
            return f"Error reviewing PR: {resp.status_code} — {resp.text}"

        return f"✅ PR #{pr_number} reviewed: {event.upper()}"


class MergePRInput(BaseModel):
    """Input schema for merging a pull request."""

    repo: str = Field(description="Repository in 'owner/repo' format")
    pr_number: int = Field(description="Pull request number")
    merge_method: str = Field(
        default="squash", description="Merge method: 'merge', 'squash', or 'rebase'"
    )


class GitHubMergePRTool(BaseTool):
    """Merges an approved pull request."""

    name: str = "Merge Pull Request"
    description: str = "Merges an approved GitHub pull request using the specified merge strategy."
    args_schema: type[BaseModel] = MergePRInput

    def _run(
        self,
        repo: str,
        pr_number: int,
        merge_method: str = "squash",
    ) -> str:
        token = os.getenv("GITHUB_PAT")
        headers = {
            "Authorization": f"token {token}",
            "Accept": "application/vnd.github+json",
        }

        resp = requests.put(
            f"https://api.github.com/repos/{repo}/pulls/{pr_number}/merge",
            headers=headers,
            json={"merge_method": merge_method},
            timeout=30,
        )

        if resp.status_code != 200:
            return f"Error merging PR: {resp.status_code} — {resp.text}"

        return f"✅ PR #{pr_number} merged via {merge_method}"
