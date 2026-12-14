from __future__ import annotations

import sys
from pathlib import Path

from hscaffold.module.rule.enforcer.command.factory.factory import EnforcerCommandRunFactory
from hscaffold.module.rule.enforcer.command.run import EnforcerCommandRun


class TestEnforcerCommandRunFactory:
    def test_create_returns_a_run(self, tmp_path: Path) -> None:
        factory = EnforcerCommandRunFactory([sys.executable, "-c", "pass"], tmp_path, {})

        assert isinstance(factory.create(), EnforcerCommandRun)

    def test_every_call_returns_a_new_run(self, tmp_path: Path) -> None:
        factory = EnforcerCommandRunFactory([sys.executable, "-c", "pass"], tmp_path, {})

        assert factory.create() is not factory.create()

    def test_the_run_carries_the_arguments_cwd_and_environment(self, tmp_path: Path) -> None:
        arguments = [sys.executable, "-c", "pass"]
        factory = EnforcerCommandRunFactory(arguments, tmp_path, {"KEY": "value"})

        run = factory.create()

        assert run.arguments == arguments
        assert run.cwd == tmp_path
        assert run.environment == {"KEY": "value"}

    def test_the_run_is_not_initialised(self, tmp_path: Path) -> None:
        run = EnforcerCommandRunFactory([sys.executable, "-c", "pass"], tmp_path, {}).create()

        assert run.result is None
        assert run.process is None
