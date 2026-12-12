from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.orchestrator.worktree.process.command.command import GitCommand
from hscaffold.orchestrator.worktree.process.command.factory.factory import GitCommandFactory
from hscaffold.runnable.factory.factory import RunnableFactory


class TestGitCommandFactory:
    def test_it_is_a_runnable_factory(self, tmp_path: Path) -> None:
        assert isinstance(GitCommandFactory("git", ["status"], tmp_path, 5), RunnableFactory)

    def test_create_returns_a_git_command_holding_its_inputs(self, tmp_path: Path) -> None:
        command = GitCommandFactory("git", ["rev-parse", "HEAD"], tmp_path, 7).create()
        assert isinstance(command, GitCommand)
        assert command.executable == "git"
        assert command.arguments == ["rev-parse", "HEAD"]
        assert command.cwd == tmp_path
        assert command.timeout_s == 7

    def test_create_returns_a_new_instance_each_call(self, tmp_path: Path) -> None:
        factory = GitCommandFactory("git", ["status"], tmp_path, 5)
        assert factory.create() is not factory.create()

    def test_the_arguments_are_copied(self, tmp_path: Path) -> None:
        arguments = ["status"]
        factory = GitCommandFactory("git", arguments, tmp_path, 5)
        arguments.append("--short")
        assert factory.create().arguments == ["status"]
