from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.bug.exception import SEBugLedgerUnreadable
from hscaffold.module.qa.bug.ledger.ledger import BugLedger
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.replay.exception import (
    SEReplayFingerprintUnknown,
    SEReplayScenarioMissing,
    SEReplayScriptMissing,
)
from hscaffold.module.qa.replay.finding.finding import ReplayFinding
from hscaffold.module.qa.scenario.store.store import ScenarioStore

UNKNOWN_FINGERPRINT = "bug-0000000000000000"


class TestReplayFinding:
    @pytest.fixture
    def report(self) -> BugReport:
        return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())

    @pytest.fixture
    def scenario(self) -> QaScenario:
        return QaScenario.model_validate(FleetContract(ContractName.SCENARIO).example())

    @pytest.fixture
    def ledger(self, tmp_path: Path, report: BugReport) -> BugLedger:
        ledger = BugLedger(tmp_path / "qa" / "ledger")
        ledger.write(report)
        return ledger

    @pytest.fixture
    def scenarios(self, tmp_path: Path, scenario: QaScenario) -> Path:
        root = tmp_path / "qa" / "scenarios"
        ScenarioStore(root).write(scenario)
        return root

    @pytest.fixture
    def finding(self, tmp_path: Path, ledger: BugLedger, scenarios: Path) -> ReplayFinding:
        return ReplayFinding(tmp_path, ledger, scenarios)

    @staticmethod
    def _write_script(project: Path, report: BugReport) -> Path:
        path = project / str(report.script)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("print('attempt')\n", encoding="utf-8")
        return path

    @staticmethod
    def _content(folder: Path) -> Dict[str, bytes]:
        return {path.name: path.read_bytes() for path in folder.iterdir()}

    def test_a_scenario_file_has_the_yaml_suffix(self) -> None:
        assert ReplayFinding.SCENARIO_SUFFIX == ".yaml"

    def test_the_report_of_a_known_fingerprint_is_given(self, finding: ReplayFinding, report: BugReport) -> None:
        assert finding.report(report.fingerprint) == report

    def test_an_unknown_fingerprint_is_refused_and_nothing_is_written(
        self, finding: ReplayFinding, ledger: BugLedger, caplog: pytest.LogCaptureFixture
    ) -> None:
        before = self._content(ledger.folder)

        with pytest.raises(SEReplayFingerprintUnknown) as caught:
            finding.report(UNKNOWN_FINGERPRINT)

        assert UNKNOWN_FINGERPRINT in caught.value.cause
        assert self._content(ledger.folder) == before
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_an_unreadable_ledger_file_keeps_the_error_of_the_ledger(
        self, finding: ReplayFinding, ledger: BugLedger, report: BugReport
    ) -> None:
        ledger.path(report.fingerprint).write_text("{", encoding="utf-8")

        with pytest.raises(SEBugLedgerUnreadable):
            finding.report(report.fingerprint)

    def test_the_script_of_a_finding_is_found_in_the_project(
        self, finding: ReplayFinding, tmp_path: Path, report: BugReport
    ) -> None:
        path = self._write_script(tmp_path, report)

        assert finding.script(report) == path

    def test_a_missing_script_is_refused_with_its_relative_path(
        self, finding: ReplayFinding, tmp_path: Path, report: BugReport, caplog: pytest.LogCaptureFixture
    ) -> None:
        with pytest.raises(SEReplayScriptMissing) as caught:
            finding.script(report)

        assert "qa/scripts/1.4/test_sc_0042.py" in caught.value.cause
        assert str(tmp_path) not in caught.value.cause
        assert any(record.levelno == logging.ERROR for record in caplog.records)

    def test_a_finding_without_a_script_is_refused_with_its_scenario(
        self, finding: ReplayFinding, report: BugReport
    ) -> None:
        without_script = report.model_copy(update={"script": None})

        with pytest.raises(SEReplayScriptMissing) as caught:
            finding.script(without_script)

        assert report.scenario in caught.value.cause

    def test_the_scenario_of_a_finding_is_read(
        self, finding: ReplayFinding, report: BugReport, scenario: QaScenario
    ) -> None:
        assert finding.scenario(report) == scenario

    def test_the_first_release_in_sorted_order_gives_the_scenario(
        self, finding: ReplayFinding, scenarios: Path, report: BugReport, scenario: QaScenario
    ) -> None:
        earlier = scenario.model_copy(update={"release": "1.3", "title": "The earlier one"})
        ScenarioStore(scenarios).write(earlier)

        assert finding.scenario(report).title == "The earlier one"

    def test_a_missing_scenario_file_is_refused(
        self, finding: ReplayFinding, scenarios: Path, report: BugReport, caplog: pytest.LogCaptureFixture
    ) -> None:
        ScenarioStore(scenarios).path_of("1.4", report.scenario).unlink()

        with pytest.raises(SEReplayScenarioMissing):
            finding.scenario(report)

        assert any(record.levelno == logging.ERROR for record in caplog.records)

    @pytest.mark.parametrize("content", [b"id: [", b"\xff\xfe", b"id: SC-1.4-TECH-0042\n"])
    def test_a_scenario_file_that_cannot_be_used_is_refused(
        self, finding: ReplayFinding, scenarios: Path, report: BugReport, content: bytes
    ) -> None:
        ScenarioStore(scenarios).path_of("1.4", report.scenario).write_bytes(content)

        with pytest.raises(SEReplayScenarioMissing):
            finding.scenario(report)

    def test_no_value_of_the_finding_is_logged(
        self, finding: ReplayFinding, report: BugReport, caplog: pytest.LogCaptureFixture
    ) -> None:
        caplog.set_level(logging.DEBUG)

        finding.report(report.fingerprint)
        finding.scenario(report)
        with pytest.raises(SEReplayScriptMissing):
            finding.script(report)

        for value in (report.expected, report.actual, str(report.quote), report.steps[-1]):
            assert value not in caplog.text
