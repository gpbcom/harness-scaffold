from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.core.git.command.command import GitCommand
from hscaffold.core.git.command.factory.factory import GitCommandFactory
from hscaffold.core.runnable.factory.factory import RunnableFactory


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

    def test_without_an_environment_the_command_holds_an_empty_dictionary(self, tmp_path: Path) -> None:
        assert GitCommandFactory("git", ["status"], tmp_path, 5).create().environment == {}

    def test_the_environment_is_handed_to_the_command(self, tmp_path: Path) -> None:
        factory = GitCommandFactory("git", ["status"], tmp_path, 5, {"GIT_INDEX_FILE": "x"})
        assert factory.create().environment == {"GIT_INDEX_FILE": "x"}

    def test_the_environment_is_copied(self, tmp_path: Path) -> None:
        environment = {"GIT_INDEX_FILE": "x"}
        factory = GitCommandFactory("git", ["status"], tmp_path, 5, environment)
        environment["OTHER"] = "y"
        assert factory.environment == {"GIT_INDEX_FILE": "x"}
        assert factory.create().environment == {"GIT_INDEX_FILE": "x"}
