from __future__ import annotations

# Standard library imports
import asyncio
import sys
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.orchestrator.worktree.exception import SEWorktreeGitFailedError
from hscaffold.orchestrator.worktree.process.command.command import GitCommand
from hscaffold.orchestrator.worktree.process.command.factory.factory import GitCommandFactory
from hscaffold.runnable.async_runnable import AsyncRunnable


class TestGitCommand:
    def _command(self, arguments: List[str], cwd: Path, executable: str = "git", timeout_s: int = 60) -> GitCommand:
        return GitCommandFactory(executable, arguments, cwd, timeout_s).create()

    def test_it_is_an_async_runnable(self, sample_repository: Path) -> None:
        assert isinstance(self._command(["status"], sample_repository), AsyncRunnable)

    def test_nothing_is_read_before_it_runs(self, sample_repository: Path) -> None:
        command = self._command(["status"], sample_repository)
        assert command.process is None
        assert command.exit_code is None
        assert command.stdout == b""
        assert command.stderr == b""

    def test_execute_keeps_the_exit_code_and_the_output(self, sample_repository: Path) -> None:
        command = self._command(["rev-parse", "--is-inside-work-tree"], sample_repository)
        asyncio.run(command.execute())
        assert command.exit_code == 0
        assert command.stdout.strip() == b"true"

    def test_a_non_zero_exit_raises_nothing_and_keeps_the_error_output(self, sample_repository: Path) -> None:
        command = self._command(["rev-parse", "--verify", "no-such-ref-xyz"], sample_repository)
        asyncio.run(command.execute())
        assert command.exit_code not in (None, 0)
        assert command.stderr

    def test_quoted_paths_are_turned_off(self, sample_repository: Path) -> None:
        command = self._command(["config", "--get", "core.quotepath"], sample_repository)
        asyncio.run(command.execute())
        assert command.stdout.strip() == b"false"

    def test_git_never_prompts(self, sample_repository: Path) -> None:
        command = self._command(["-c", "alias.prompt=!printenv GIT_TERMINAL_PROMPT", "prompt"], sample_repository)
        asyncio.run(command.execute())
        assert command.stdout.strip() == b"0"

    def test_it_runs_in_its_folder(self, sample_repository: Path) -> None:
        command = self._command(["rev-parse", "--show-toplevel"], sample_repository)
        asyncio.run(command.execute())
        assert Path(command.stdout.decode("utf-8").strip()).resolve() == sample_repository

    @pytest.mark.parametrize(
        ("arguments", "sub_command"),
        [(["rev-parse", "HEAD"], "rev-parse"), (["-C", "x"], "x"), (["--version"], "git"), ([], "git")],
    )
    def test_the_sub_command_is_the_first_argument_that_is_no_option(
        self, sample_repository: Path, arguments: List[str], sub_command: str
    ) -> None:
        assert self._command(arguments, sample_repository).sub_command == sub_command

    def test_a_missing_executable_raises_a_git_failure(self, sample_repository: Path) -> None:
        command = self._command(["status"], sample_repository, executable="no-such-git-xyz")
        with pytest.raises(SEWorktreeGitFailedError) as caught:
            asyncio.run(command.execute())
        assert "status" in caught.value.cause
        assert command.process is None

    @pytest.mark.skipif(sys.platform == "win32", reason="The stand-in for a hung Git is a POSIX shell script.")
    def test_a_timeout_raises_a_git_failure_and_kills_the_process(
        self, sample_repository: Path, tmp_path: Path
    ) -> None:
        hung_git = tmp_path / "hung-git"
        hung_git.write_text("#!/bin/sh\nexec sleep 30\n", encoding="utf-8")
        hung_git.chmod(0o755)
        command = self._command(["status"], sample_repository, executable=str(hung_git), timeout_s=1)
        with pytest.raises(SEWorktreeGitFailedError) as caught:
            asyncio.run(command.execute())
        assert "took longer than 1 seconds" in caught.value.cause
        assert command.process is not None
        assert command.process.returncode is not None
        assert command.exit_code is None

    def test_close_without_a_start_does_nothing(self, sample_repository: Path) -> None:
        command = self._command(["status"], sample_repository)
        asyncio.run(command.close())
        assert command.process is None

    def test_close_after_the_end_leaves_the_exit_code(self, sample_repository: Path) -> None:
        command = self._command(["status"], sample_repository)
        asyncio.run(command.execute())
        asyncio.run(command.close())
        assert command.exit_code == 0
