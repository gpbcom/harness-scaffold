from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.orchestrator.worktrees.exceptions import SEWorktreeGitFailedError
from hscaffold.orchestrator.worktrees.processes.worktree_process import GitProcess


class TestGitProcess:
    def test_call_returns_stdout(self, sample_repository: Path) -> None:
        assert GitProcess().call(["rev-parse", "--is-inside-work-tree"], sample_repository).strip() == "true"

    def test_a_non_zero_exit_raises_a_git_failure(self, sample_repository: Path) -> None:
        with pytest.raises(SEWorktreeGitFailedError):
            GitProcess().call(["rev-parse", "--verify", "no-such-ref-xyz"], sample_repository)

    def test_a_failure_names_the_sub_command(self, sample_repository: Path) -> None:
        with pytest.raises(SEWorktreeGitFailedError) as caught:
            GitProcess().call(["rev-parse", "--verify", "no-such-ref-xyz"], sample_repository)
        assert "rev-parse" in caught.value.cause

    def test_a_missing_executable_raises_a_git_failure(self, sample_repository: Path) -> None:
        with pytest.raises(SEWorktreeGitFailedError):
            GitProcess(executable="no-such-git-xyz").call(["status"], sample_repository)

    def test_a_missing_executable_raises_a_git_failure_on_a_probe(self, sample_repository: Path) -> None:
        with pytest.raises(SEWorktreeGitFailedError):
            GitProcess(executable="no-such-git-xyz").probe(["status"], sample_repository)

    def test_probe_returns_the_exit_code_and_the_stderr_without_raising(self, sample_repository: Path) -> None:
        code, stderr = GitProcess().probe(["rev-parse", "--verify", "no-such-ref-xyz"], sample_repository)
        assert code != 0
        assert isinstance(stderr, str)

    def test_probe_returns_zero_when_git_succeeds(self, sample_repository: Path) -> None:
        code, _ = GitProcess().probe(["status"], sample_repository)
        assert code == 0

    def test_call_bytes_returns_bytes(self, sample_repository: Path) -> None:
        output = GitProcess().call_bytes(["ls-files", "-z"], sample_repository)
        assert isinstance(output, bytes)
        assert b"README.md" in output

    def test_a_non_ascii_path_is_printed_unquoted(self, sample_repository: Path) -> None:
        (sample_repository / "café.txt").write_text("x\n", encoding="utf-8")
        subprocess.run(["git", "add", "café.txt"], cwd=sample_repository, check=True, capture_output=True)
        assert "café.txt" in GitProcess().call(["diff", "--cached", "--name-only"], sample_repository)
