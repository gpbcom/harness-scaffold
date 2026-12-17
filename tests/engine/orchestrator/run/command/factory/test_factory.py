from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.run.command.command import FixedCommand
from hscaffold.engine.orchestrator.run.command.factory.factory import FixedCommandFactory


class TestFixedCommandFactory:
    def test_it_is_a_runnable_factory(self, tmp_path: Path) -> None:
        assert isinstance(FixedCommandFactory([sys.executable], tmp_path), RunnableFactory)

    def test_create_returns_a_fixed_command_holding_the_argv_and_folder(self, tmp_path: Path) -> None:
        argv = [sys.executable, "-c", "pass"]
        command = FixedCommandFactory(argv, tmp_path).create()
        assert isinstance(command, FixedCommand)
        assert command.argv == argv
        assert command.cwd == tmp_path

    def test_create_returns_a_new_instance_each_call(self, tmp_path: Path) -> None:
        factory = FixedCommandFactory([sys.executable], tmp_path)
        assert factory.create() is not factory.create()
