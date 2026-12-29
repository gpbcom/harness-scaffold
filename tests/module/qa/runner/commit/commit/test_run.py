from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.qa.commit.enums import CommitVerdictReason
from hscaffold.module.qa.runner.canary.canary import Canary
from hscaffold.module.qa.runner.commit.commit import CommitRun
from hscaffold.module.qa.runner.run.run import IsolatedRun
from tests.e2e.qa.runner.run.helpers import shipped_settings
from tests.module.qa.runner.commit.commit.helpers import (
    ADDRESS,
    BASELINE_RUN,
    BUILD,
    CITING_ID,
    COMMIT,
    CONTAINER_COMMAND,
    CONTRACT,
    DELIVERED_ID,
    KNOWN_FINGERPRINT,
    PLANTED_FINGERPRINT,
    RELEASE,
    a_bug_report,
    a_commit_run,
    a_planted_verdict,
    a_qa_config,
    container_arguments,
    environment_marker,
    expected_input,
    expected_run_id,
)


class TestCommitRun:
    @staticmethod
    def play(
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        status: Optional[str],
        baseline_run: Optional[str] = None,
        degraded: bool = False,
    ) -> CommitRun:
        if status is not None:
            monkeypatch.setenv("HSCAFFOLD_STAND_IN_COPY", str(a_planted_verdict(project, status, degraded)))
        run = a_commit_run(project, a_qa_config(project), baseline_run=baseline_run)
        asyncio.run(run.execute())
        return run

    def test_the_environment_command_starts_for_the_commit_in_the_project(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self.play(project, monkeypatch, "pass")

        marker = environment_marker(project)
        assert marker["commit"] == COMMIT
        assert marker["variable"] == COMMIT
        assert Path(marker["folder"]).resolve() == project.resolve()

    def test_the_isolated_run_tests_the_build_the_environment_printed(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        run = self.play(project, monkeypatch, "pass")

        assert run.isolated is not None
        assert run.isolated.target == ADDRESS
        assert run.isolated.contract == CONTRACT
        assert run.isolated.run_input == expected_input(project)
        assert run.isolated.run_input.build == BUILD
        assert run.isolated.run_input.release == RELEASE
        assert run.run_id == expected_run_id(project)

    def test_an_environment_without_a_contract_gives_an_isolated_run_without_one(self, project: Path) -> None:
        run = a_commit_run(project, a_qa_config(project, contract="-"))

        asyncio.run(run.execute())

        assert run.isolated is not None
        assert run.isolated.contract is None

    def test_the_regression_scripts_and_the_ticket_scenarios_end_the_container_command(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        run = self.play(project, monkeypatch, "pass")

        expected: List[str] = [*CONTAINER_COMMAND, DELIVERED_ID, CITING_ID]
        assert [scenario.id for scenario in run.selected] == [DELIVERED_ID, CITING_ID]
        assert run.run_id is not None
        assert container_arguments(project, run.run_id)[-len(expected) :] == expected

    def test_the_run_is_isolated_and_leaves_no_canary_nor_export_behind(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_COPY", str(a_planted_verdict(project, "pass")))
        settings = shipped_settings()
        run = a_commit_run(project, a_qa_config(project), settings=settings)

        asyncio.run(run.execute())

        assert run.isolated is not None
        assert run.isolated.settings is settings
        assert run.run_id is not None
        arguments = container_arguments(project, run.run_id)
        assert f"{settings.network}-{run.run_id}" in arguments
        assert any(argument.startswith("HTTPS_PROXY=http://127.0.0.1:") for argument in arguments)
        assert not (project / "code" / Canary.FILE_NAME).exists()
        assert not (project / "runs" / run.run_id / IsolatedRun.SPEC_FOLDER).exists()

    def test_the_environment_is_stopped_once_the_run_is_closed(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        run = self.play(project, monkeypatch, "pass")

        assert run.environment is not None
        assert run.environment.exit_code is not None

    @pytest.mark.parametrize(
        ("status", "degraded", "reason", "passed"),
        [
            ("pass", False, CommitVerdictReason.PASS, True),
            ("pass-with-findings", True, CommitVerdictReason.DEGRADED, False),
            ("blocked", False, CommitVerdictReason.BLOCKED, False),
            ("aborted", False, CommitVerdictReason.ABORTED, False),
        ],
    )
    def test_the_status_of_the_run_decides_the_verdict(
        self,
        project: Path,
        monkeypatch: pytest.MonkeyPatch,
        status: str,
        degraded: bool,
        reason: CommitVerdictReason,
        passed: bool,
    ) -> None:
        run = self.play(project, monkeypatch, status, degraded=degraded)

        assert run.verdict is not None
        assert run.verdict.reason is reason
        assert run.verdict.passed is passed
        assert run.verdict.commit == COMMIT
        assert run.verdict.build == BUILD
        assert run.verdict.run_id == expected_run_id(project)

    def test_findings_the_baseline_run_already_had_pass(self, project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        a_bug_report(project, KNOWN_FINGERPRINT, [BASELINE_RUN, expected_run_id(project)])

        run = self.play(project, monkeypatch, "pass-with-findings", baseline_run=BASELINE_RUN)

        assert run.verdict is not None
        assert run.verdict.reason is CommitVerdictReason.KNOWN_FINDINGS
        assert run.verdict.passed is True
        assert run.verdict.new_fingerprints == []

    def test_a_finding_the_baseline_run_did_not_have_fails_the_commit(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        a_bug_report(project, KNOWN_FINGERPRINT, [BASELINE_RUN, expected_run_id(project)])
        a_bug_report(project, PLANTED_FINGERPRINT, [expected_run_id(project)])

        run = self.play(project, monkeypatch, "pass-with-findings", baseline_run=BASELINE_RUN)

        assert run.verdict is not None
        assert run.verdict.reason is CommitVerdictReason.NEW_FINDING
        assert run.verdict.passed is False
        assert run.verdict.new_fingerprints == [PLANTED_FINGERPRINT]

    def test_a_run_without_a_verdict_file_is_aborted(self, project: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        run = self.play(project, monkeypatch, None)

        assert run.verdict is not None
        assert run.verdict.reason is CommitVerdictReason.ABORTED
        assert run.verdict.passed is False
        assert run.verdict.build == BUILD

    def test_a_run_whose_network_cannot_be_created_is_aborted(
        self, project: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("HSCAFFOLD_STAND_IN_NETWORK_EXIT", "1")

        run = self.play(project, monkeypatch, None)

        assert run.verdict is not None
        assert run.verdict.reason is CommitVerdictReason.ABORTED
        assert run.verdict.passed is False
        assert run.verdict.build == BUILD
        assert run.environment is not None
        assert run.environment.exit_code is not None
