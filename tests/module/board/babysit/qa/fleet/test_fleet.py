from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import CheckState, ReviewState
from hscaffold.model.module.board.watch.enums import MergeStatus
from hscaffold.model.module.board.watch.watch import PullRequestWatch
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.model.module.qa.commit.verdict.verdict import CommitVerdict
from hscaffold.module.board.babysit.qa.fleet.fleet import FleetRoundQa
from tests.module.qa.runner.commit.commit.helpers import (
    COMMIT,
    a_config,
    a_qa_config,
    environment_command,
    marker_path,
)


class TestFleetRoundQa:
    def a_watch(self, head_sha: Optional[str]) -> PullRequestWatch:
        return PullRequestWatch.model_validate(
            {
                "number": 42,
                "url": "https://example.invalid/pull/42",
                "ticket": "T9.01",
                "head": "feature/T9.01",
                "base": "develop",
                "head-sha": head_sha,
                "draft": False,
                "automerge": True,
                "checks": CheckState.SUCCESS,
                "review": ReviewState.CHANGES_REQUESTED,
                "merge": MergeStatus.WAITS_FOR_CHECKS,
                "read-at": datetime(2027, 3, 2, 9, 30, tzinfo=UTC),
            }
        )

    def a_verdict(self, root: Path, config: HarnessConfig, head_sha: Optional[str]) -> CommitVerdict:
        return asyncio.run(FleetRoundQa(root).verdict(config, self.a_watch(head_sha), "T9.01"))

    @pytest.mark.parametrize(
        ("qa_module", "section"),
        [
            (False, "command"),
            (True, None),
            (True, "empty"),
        ],
        ids=["module-off", "no-qa-section", "no-build-environment"],
    )
    def test_a_project_without_the_qa_fleet_set_up_does_not_pass_and_starts_nothing(
        self, tmp_path: Path, qa_module: bool, section: Optional[str]
    ) -> None:
        sections: Dict[str, Dict[str, JsonValue]] = {
            "command": {"build-environment": [str(item) for item in environment_command(tmp_path)]},
            "empty": {},
        }
        config = a_config(qa_module, sections[section] if section else None)

        verdict = self.a_verdict(tmp_path, config, COMMIT)

        assert verdict.passed is False
        assert verdict.reason is CommitVerdictReason.NOT_SET_UP
        assert verdict.commit == COMMIT
        assert not marker_path(tmp_path).exists()

    def test_a_pull_request_without_a_head_commit_does_not_pass_and_starts_nothing(self, tmp_path: Path) -> None:
        verdict = self.a_verdict(tmp_path, a_qa_config(tmp_path), None)

        assert verdict.passed is False
        assert verdict.reason is CommitVerdictReason.NOT_SET_UP
        assert verdict.commit == "0" * 40
        assert not marker_path(tmp_path).exists()
