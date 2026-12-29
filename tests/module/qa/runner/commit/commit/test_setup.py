from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import Dict, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from tests.module.qa.runner.commit.commit.helpers import (
    COMMIT,
    a_commit_run,
    a_config,
    a_qa_config,
    environment_command,
    marker_path,
    run_folders,
)


class TestCommitRunSetup:
    @pytest.mark.parametrize(
        ("qa_module", "section"),
        [
            (False, "command"),
            (True, None),
            (True, "empty"),
        ],
        ids=["module-off", "no-qa-section", "no-build-environment"],
    )
    def test_a_project_without_the_qa_fleet_set_up_starts_nothing(
        self, project: Path, qa_module: bool, section: Optional[str], caplog: pytest.LogCaptureFixture
    ) -> None:
        sections: Dict[str, Dict[str, JsonValue]] = {
            "command": {"build-environment": [str(item) for item in environment_command(project)]},
            "empty": {},
        }
        config = a_config(qa_module, sections[section] if section else None)
        run = a_commit_run(project, config)

        with caplog.at_level(logging.WARNING):
            asyncio.run(run.execute())

        assert run.set_up() is False
        assert run.verdict is not None
        assert run.verdict.reason is CommitVerdictReason.NOT_SET_UP
        assert run.verdict.passed is False
        assert run.verdict.commit == COMMIT
        assert any(record.levelno == logging.WARNING for record in caplog.records)
        assert not marker_path(project).exists()
        assert run.environment is None
        assert run.isolated is None
        assert run_folders(project) == []

    def test_a_project_with_the_module_on_and_a_command_is_set_up(self, project: Path) -> None:
        run = a_commit_run(project, a_qa_config(project))

        assert run.set_up() is True

    def test_a_failing_environment_command_aborts_without_an_isolated_run(self, project: Path) -> None:
        run = a_commit_run(project, a_qa_config(project, mode="fail"))

        asyncio.run(run.execute())

        assert marker_path(project).exists()
        assert run.verdict is not None
        assert run.verdict.reason is CommitVerdictReason.ABORTED
        assert run.verdict.passed is False
        assert run.isolated is None
        assert run_folders(project) == []
