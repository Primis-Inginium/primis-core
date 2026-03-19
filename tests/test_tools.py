"""Tests for the Primis Development Crew."""

import pytest
from unittest.mock import patch, MagicMock


class TestGitHubIssueTool:
    """Tests for the GitHub Issue creation tool."""

    @patch("primis_core.tools.github_issue_tool.requests.post")
    @patch.dict("os.environ", {"GITHUB_PAT": "test-token"})
    def test_create_issue_success(self, mock_post):
        from primis_core.tools.github_issue_tool import GitHubIssueTool

        mock_post.return_value = MagicMock(
            status_code=201,
            json=lambda: {
                "number": 1,
                "html_url": "https://github.com/test/repo/issues/1",
                "id": 12345,
            },
        )

        tool = GitHubIssueTool()
        result = tool._run(
            repo="test/repo",
            title="Test Issue",
            body="Test body",
            labels=["feature"],
        )

        assert "Created issue #1" in result
        mock_post.assert_called_once()

    @patch("primis_core.tools.github_issue_tool.requests.post")
    @patch.dict("os.environ", {"GITHUB_PAT": "test-token"})
    def test_create_issue_failure(self, mock_post):
        from primis_core.tools.github_issue_tool import GitHubIssueTool

        mock_post.return_value = MagicMock(
            status_code=422,
            text="Validation Failed",
        )

        tool = GitHubIssueTool()
        result = tool._run(
            repo="test/repo",
            title="",
            body="",
        )

        assert "Error" in result

    def test_missing_github_pat(self):
        from primis_core.tools.github_issue_tool import GitHubIssueTool

        tool = GitHubIssueTool()
        with patch.dict("os.environ", {}, clear=True):
            with pytest.raises(ValueError, match="GITHUB_PAT"):
                tool._run(repo="test/repo", title="Test", body="Test")


class TestGitHubPRTool:
    """Tests for the GitHub PR creation tool."""

    @patch("primis_core.tools.github_pr_tool.requests.post")
    @patch.dict("os.environ", {"GITHUB_PAT": "test-token"})
    def test_create_pr_success(self, mock_post):
        from primis_core.tools.github_pr_tool import GitHubPRTool

        mock_post.return_value = MagicMock(
            status_code=201,
            json=lambda: {
                "number": 10,
                "html_url": "https://github.com/test/repo/pull/10",
            },
        )

        tool = GitHubPRTool()
        result = tool._run(
            repo="test/repo",
            title="feat: add login",
            body="Implements login",
            head="feature/1-login",
            base="main",
            issue_number=1,
        )

        assert "Created PR #10" in result

    @patch("primis_core.tools.github_pr_tool.requests.post")
    @patch.dict("os.environ", {"GITHUB_PAT": "test-token"})
    def test_create_pr_with_issue_link(self, mock_post):
        from primis_core.tools.github_pr_tool import GitHubPRTool

        mock_post.return_value = MagicMock(
            status_code=201,
            json=lambda: {"number": 10, "html_url": "https://github.com/test/repo/pull/10"},
        )

        tool = GitHubPRTool()
        tool._run(
            repo="test/repo",
            title="feat: add login",
            body="Implements login",
            head="feature/1-login",
            issue_number=5,
        )

        call_args = mock_post.call_args
        body = call_args[1]["json"]["body"]
        assert "Closes #5" in body


class TestCodeAnalysisTool:
    """Tests for the code analysis tool."""

    def test_detect_node_project(self, tmp_path):
        from primis_core.tools.code_analysis_tool import CodeAnalysisTool

        (tmp_path / "package.json").write_text("{}")
        tool = CodeAnalysisTool()
        assert tool._detect_project_type(str(tmp_path)) == "node"

    def test_detect_python_project(self, tmp_path):
        from primis_core.tools.code_analysis_tool import CodeAnalysisTool

        (tmp_path / "pyproject.toml").write_text("")
        tool = CodeAnalysisTool()
        assert tool._detect_project_type(str(tmp_path)) == "python"

    def test_detect_unknown_project(self, tmp_path):
        from primis_core.tools.code_analysis_tool import CodeAnalysisTool

        tool = CodeAnalysisTool()
        assert tool._detect_project_type(str(tmp_path)) == "unknown"

    def test_invalid_directory(self):
        from primis_core.tools.code_analysis_tool import CodeAnalysisTool

        tool = CodeAnalysisTool()
        result = tool._run(working_dir="/nonexistent/path")
        assert "Directory not found" in result
