"""
Primis-Inginium Development Crew — CrewAI Orchestration

Defines the autonomous development crew with 4 agents and 5 chained tasks.
Uses hierarchical process with the PM as manager agent.
"""

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from primis_core.tools.github_issue_tool import GitHubIssueTool, GitHubListIssuesTool
from primis_core.tools.github_pr_tool import GitHubPRTool, GitHubReviewPRTool, GitHubMergePRTool
from primis_core.tools.postgres_log_tool import (
    PostgresLogTool,
    PostgresTokenUsageTool,
    PostgresQualityMetricsTool,
)
from primis_core.tools.code_analysis_tool import CodeAnalysisTool
from primis_core.callbacks.progress_callback import on_task_complete


@CrewBase
class PrimisDevCrew:
    """The autonomous development crew for Primis-Inginium.
    
    Agents:
        - Project Manager: Breaks requirements into GitHub issues
        - Software Architect: Designs technical solutions
        - Developer: Implements code and creates PRs
        - Code Reviewer: Reviews and approves PRs
    
    Process: Hierarchical (PM delegates to specialists)
    """

    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # ── Agents ──────────────────────────────────────────────

    @agent
    def project_manager(self) -> Agent:
        return Agent(
            config=self.agents_config["project_manager"],
            tools=[
                GitHubIssueTool(),
                GitHubListIssuesTool(),
                PostgresLogTool(),
            ],
        )

    @agent
    def software_architect(self) -> Agent:
        return Agent(
            config=self.agents_config["software_architect"],
            tools=[CodeAnalysisTool()],
        )

    @agent
    def developer(self) -> Agent:
        return Agent(
            config=self.agents_config["developer"],
            tools=[
                GitHubIssueTool(),
                GitHubPRTool(),
                PostgresLogTool(),
                PostgresTokenUsageTool(),
                CodeAnalysisTool(),
            ],
        )

    @agent
    def code_reviewer(self) -> Agent:
        return Agent(
            config=self.agents_config["code_reviewer"],
            tools=[
                GitHubReviewPRTool(),
                GitHubMergePRTool(),
                PostgresLogTool(),
                PostgresQualityMetricsTool(),
                CodeAnalysisTool(),
            ],
        )

    # ── Tasks ───────────────────────────────────────────────

    @task
    def parse_requirements(self) -> Task:
        return Task(
            config=self.tasks_config["parse_requirements"],
            callback=on_task_complete,
        )

    @task
    def create_github_issues(self) -> Task:
        return Task(
            config=self.tasks_config["create_github_issues"],
            callback=on_task_complete,
        )

    @task
    def design_solution(self) -> Task:
        return Task(
            config=self.tasks_config["design_solution"],
            callback=on_task_complete,
        )

    @task
    def implement_code(self) -> Task:
        return Task(
            config=self.tasks_config["implement_code"],
            callback=on_task_complete,
        )

    @task
    def review_code(self) -> Task:
        return Task(
            config=self.tasks_config["review_code"],
            callback=on_task_complete,
        )

    # ── Crew ────────────────────────────────────────────────

    @crew
    def crew(self) -> Crew:
        """Assembles the full development crew."""
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.hierarchical,
            manager_agent=self.project_manager(),
            verbose=True,
            memory=True,
            planning=True,
        )


class PlanningCrew:
    """A lightweight crew for the planning phase only.
    
    Use this when you only need to parse requirements and create issues,
    without running the full implementation pipeline.
    """

    def __init__(self):
        self.full_crew = PrimisDevCrew()

    def crew(self) -> Crew:
        pm = self.full_crew.project_manager()
        return Crew(
            agents=[pm],
            tasks=[
                self.full_crew.parse_requirements(),
                self.full_crew.create_github_issues(),
            ],
            process=Process.sequential,
            verbose=True,
            memory=True,
        )
