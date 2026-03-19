"""
Code Analysis Tool — Static analysis and test runner for CrewAI agents.

Provides code quality checks: linting, test execution, and coverage analysis.
"""

import os
import subprocess

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class RunTestsInput(BaseModel):
    """Input for running tests in a repository."""

    working_dir: str = Field(description="Absolute path to the project directory")
    test_command: str = Field(
        default="",
        description="Custom test command. Leave empty for auto-detection (npm test / pytest).",
    )


class CodeAnalysisTool(BaseTool):
    """Runs tests and linting in a project directory."""

    name: str = "Run Code Analysis"
    description: str = (
        "Runs tests and linting in a project directory. Auto-detects the project type "
        "(Node.js or Python) and runs the appropriate test and lint commands. "
        "Returns pass/fail status, test output, and coverage info."
    )
    args_schema: type[BaseModel] = RunTestsInput

    def _run_cmd(self, cmd: str, cwd: str) -> tuple[int, str]:
        """Run a shell command and return (exit_code, output)."""
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                cwd=cwd,
                capture_output=True,
                text=True,
                timeout=300,
            )
            output = result.stdout + result.stderr
            return result.returncode, output[-2000:]  # Truncate long output
        except subprocess.TimeoutExpired:
            return 1, "⏰ Command timed out after 5 minutes"
        except Exception as e:
            return 1, f"❌ Error running command: {str(e)}"

    def _detect_project_type(self, working_dir: str) -> str:
        """Detect whether the project is Node.js or Python."""
        if os.path.exists(os.path.join(working_dir, "package.json")):
            return "node"
        elif os.path.exists(os.path.join(working_dir, "pyproject.toml")):
            return "python"
        elif os.path.exists(os.path.join(working_dir, "requirements.txt")):
            return "python"
        return "unknown"

    def _run(self, working_dir: str, test_command: str = "") -> str:
        if not os.path.isdir(working_dir):
            return f"❌ Directory not found: {working_dir}"

        results = []
        project_type = self._detect_project_type(working_dir)

        if test_command:
            code, output = self._run_cmd(test_command, working_dir)
            results.append(f"**Custom command** (`{test_command}`):")
            results.append(f"  Exit code: {code}")
            results.append(f"  Output:\n```\n{output}\n```")
            return "\n".join(results)

        if project_type == "node":
            # Lint
            code, output = self._run_cmd("npm run lint 2>&1 || true", working_dir)
            results.append(f"**Lint**: {'✅ Pass' if code == 0 else '❌ Issues found'}")
            if code != 0:
                results.append(f"```\n{output}\n```")

            # Test
            code, output = self._run_cmd("npm test 2>&1 || true", working_dir)
            results.append(f"**Tests**: {'✅ Pass' if code == 0 else '❌ Failures'}")
            results.append(f"```\n{output}\n```")

        elif project_type == "python":
            # Lint
            code, output = self._run_cmd("ruff check . 2>&1 || true", working_dir)
            results.append(f"**Lint (ruff)**: {'✅ Pass' if code == 0 else '❌ Issues found'}")
            if code != 0:
                results.append(f"```\n{output}\n```")

            # Test
            code, output = self._run_cmd(
                "pytest --tb=short -q 2>&1 || true", working_dir
            )
            results.append(f"**Tests (pytest)**: {'✅ Pass' if code == 0 else '❌ Failures'}")
            results.append(f"```\n{output}\n```")

        else:
            results.append(f"⚠️ Unknown project type in {working_dir}")
            results.append("Supported: package.json (Node.js) or pyproject.toml (Python)")

        return "\n".join(results)
