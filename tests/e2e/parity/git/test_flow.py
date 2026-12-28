from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Callable, Dict, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.board.publication.exception import SEPublicationBranchRefused
from hscaffold.module.board.publication.publication import BranchPublication


class TestGitFlowParity:
    def _guard(
        self, run_hook: Callable[[str, Dict[str, JsonValue]], Tuple[ExitCode, str]], root: Path, command: str
    ) -> ExitCode:
        code, _ = run_hook("guard-git", {"cwd": str(root), "tool_name": "Bash", "tool_input": {"command": command}})
        return code

    @pytest.mark.parametrize("branch", ["develop", "main"])
    def test_an_agent_cannot_push_to_a_long_lived_branch(
        self,
        branch: str,
        project: Path,
        run_hook: Callable[[str, Dict[str, JsonValue]], Tuple[ExitCode, str]],
    ) -> None:
        """Proves the parity rows of ``TKT-15`` and ``.claude/hooks/guard_git.py``."""
        assert self._guard(run_hook, project, f"git push origin {branch}") == ExitCode.USAGE

    @pytest.mark.parametrize(
        "command",
        [
            "git commit --no-verify -m work",
            "git push --force origin HEAD:develop",
            "git branch -D main",
            "git -c core.hooksPath=/dev/null commit -m work",
            "gh pr merge 12",
        ],
    )
    def test_an_agent_cannot_skip_a_check_or_merge_by_itself(
        self,
        command: str,
        project: Path,
        run_hook: Callable[[str, Dict[str, JsonValue]], Tuple[ExitCode, str]],
    ) -> None:
        """Proves the parity row of ``.claude/hooks/guard_git.py``."""
        assert self._guard(run_hook, project, command) == ExitCode.USAGE

    def test_an_agent_reads_the_repository_freely(
        self,
        project: Path,
        run_hook: Callable[[str, Dict[str, JsonValue]], Tuple[ExitCode, str]],
    ) -> None:
        """Proves the parity row of ``.claude/hooks/guard_git.py``."""
        assert self._guard(run_hook, project, "git status && git log --oneline") == ExitCode.SUCCESS

    @pytest.mark.parametrize("branch", ["develop", "main", "wip/thing"])
    def test_only_a_gitflow_work_branch_is_published(
        self,
        branch: str,
        project: Path,
        remote: Path,
        console: TerminalConsole,
        git: Callable[..., str],
    ) -> None:
        """Proves the parity row of ``TKT-15``."""
        if branch.startswith("wip/"):
            git(project, "switch", "-q", "-c", branch)
        else:
            git(project, "switch", "-q", branch)
        before = git(remote, "for-each-ref", "--format=%(refname) %(objectname)")

        with pytest.raises(SEPublicationBranchRefused):
            asyncio.run(BranchPublication(project, console=console).publish())

        assert git(remote, "for-each-ref", "--format=%(refname) %(objectname)") == before

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="The engine lacks git hooks that refuse a commit on the development or main branch.",
    )
    def test_a_commit_on_the_development_branch_is_refused(self, project: Path, git: Callable[..., str]) -> None:
        """Proves the parity row of ``.claude/scripts/github/gitflow.py``."""
        (project / "direct.txt").write_text("direct\n", encoding="utf-8")
        git(project, "add", "direct.txt")

        done = subprocess.run(["git", "commit", "-q", "-m", "Direct work"], cwd=project, capture_output=True)

        assert done.returncode != 0

    @pytest.mark.xfail(
        strict=True,
        raises=AssertionError,
        reason="The engine lacks a commit hook that formats the staged files.",
    )
    def test_the_staged_python_files_are_formatted_at_commit(self, project: Path, git: Callable[..., str]) -> None:
        """Proves the parity row of ``.claude/scripts/github/tidy_staged.py``."""
        git(project, "switch", "-q", "-c", "feature/untidy")
        (project / "untidy.py").write_text("value=  {  'a':1 }\n", encoding="utf-8")
        git(project, "add", "untidy.py")

        git(project, "commit", "-q", "-m", "Add an untidy file")

        assert git(project, "show", "HEAD:untidy.py") == 'value = {"a": 1}'
