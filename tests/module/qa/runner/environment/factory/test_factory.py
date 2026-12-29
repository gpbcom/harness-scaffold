from __future__ import annotations

# Standard library imports
from logging import getLogger
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.qa.runner.environment.environment import BuildEnvironmentProcess
from hscaffold.module.qa.runner.environment.factory.factory import BuildEnvironmentFactory


class TestBuildEnvironmentFactory:
    @pytest.mark.parametrize(
        ("start_timeout_s", "expected_s"),
        [(None, BuildEnvironmentProcess.START_TIMEOUT_S), (12.5, 12.5)],
    )
    def test_create_gives_a_process_carrying_the_arguments(
        self, tmp_path: Path, start_timeout_s: Optional[float], expected_s: float
    ) -> None:
        factory = BuildEnvironmentFactory(("build-tool", "--quick"), "0a1b2c3", tmp_path, start_timeout_s)

        process = factory.create()

        assert isinstance(process, BuildEnvironmentProcess)
        assert process.command == ["build-tool", "--quick"]
        assert process.commit == "0a1b2c3"
        assert process.folder == tmp_path
        assert process.start_timeout_s == expected_s
        assert process.environment is None
        assert process.exit_code is None

    def test_create_gives_a_new_process_each_time(self, tmp_path: Path) -> None:
        factory = BuildEnvironmentFactory(["build-tool"], "0a1b2c3", tmp_path)

        assert factory.create() is not factory.create()

    def test_the_process_logs_under_its_own_logger(self, tmp_path: Path) -> None:
        logger = getLogger("factory-of-the-test")
        factory = BuildEnvironmentFactory(["build-tool"], "0a1b2c3", tmp_path, logger=logger)

        assert factory.create().logger is not logger
