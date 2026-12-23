from __future__ import annotations

import re
from datetime import date
from typing import List, Optional

import pytest

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.bug.replay.enums import ReplayOutcome
from hscaffold.model.module.qa.bug.replay.replay import BugReplay
from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.replay.text.text import ReplayText


class TestReplayText:
    @staticmethod
    def _report() -> BugReport:
        return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())

    @staticmethod
    def _scenario() -> QaScenario:
        scenario = QaScenario.model_validate(FleetContract(ContractName.SCENARIO).example())
        return scenario.model_copy(update={"then": ["The order is open (UC-A1-04)", "The line is refused (UC-A1-04)"]})

    @staticmethod
    def _reproduced(failed_then: int = 1, degraded: bool = False, evidence: Optional[List[str]] = None) -> BugReplay:
        return BugReplay(
            date=date(2027, 3, 2),
            build="build-1.4.1",
            outcome=ReplayOutcome.REPRODUCED,
            degraded=degraded,
            failed_then=failed_then,
            evidence=evidence if evidence is not None else [],
        )

    @staticmethod
    def _passed(degraded: bool = False, evidence: Optional[List[str]] = None) -> BugReplay:
        return BugReplay(
            date=date(2027, 3, 2),
            build="build-1.4.1",
            outcome=ReplayOutcome.NOT_REPRODUCED,
            degraded=degraded,
            evidence=evidence if evidence is not None else [],
        )

    def test_a_reproduced_replay_prints_the_failed_line_the_quotation_and_the_sorted_evidence(self) -> None:
        replay = self._reproduced(evidence=["qa/runs/replay-1/screen.png", "qa/runs/replay-1/response.txt"])

        lines = ReplayText().lines(self._report(), self._scenario(), replay, False)

        assert lines == [
            "Reproduced bug-5c0d2f19a7e3b641 on build build-1.4.1.",
            "Failed: The line is refused (UC-A1-04)",
            'Specification (UC-A1-04): "A closed order refuses new lines"',
            "Evidence: qa/runs/replay-1/response.txt",
            "Evidence: qa/runs/replay-1/screen.png",
        ]

    def test_the_specification_refs_are_joined_with_commas(self) -> None:
        report = self._report().model_copy(update={"spec_refs": ["UC-A1-04", "UC-A1-05"]})

        lines = ReplayText().lines(report, self._scenario(), self._reproduced(), False)

        assert lines[-1] == 'Specification (UC-A1-04, UC-A1-05): "A closed order refuses new lines"'

    def test_a_report_without_a_quotation_prints_no_specification_line(self) -> None:
        report = self._report().model_copy(update={"quote": None})

        lines = ReplayText().lines(report, self._scenario(), self._reproduced(), False)

        assert lines == [
            "Reproduced bug-5c0d2f19a7e3b641 on build build-1.4.1.",
            "Failed: The line is refused (UC-A1-04)",
        ]

    def test_a_replay_that_passes_says_it_was_not_reproduced_and_names_no_failed_line(self) -> None:
        replay = self._passed(evidence=["qa/runs/replay-1/response.txt"])

        lines = ReplayText().lines(self._report(), self._scenario(), replay, False)

        assert lines == [
            "Not reproduced on this build: build-1.4.1.",
            "Evidence: qa/runs/replay-1/response.txt",
        ]

    @pytest.mark.parametrize("reproduced", [True, False])
    def test_a_degraded_replay_says_so_first(self, reproduced: bool) -> None:
        replay = self._reproduced(degraded=True) if reproduced else self._passed(degraded=True)

        lines = ReplayText().lines(self._report(), self._scenario(), replay, False)

        assert lines[0] == ReplayText.DEGRADED
        assert lines.count(ReplayText.DEGRADED) == 1

    @pytest.mark.parametrize("reproduced", [True, False])
    def test_a_quarantined_script_says_so_first(self, reproduced: bool) -> None:
        replay = self._reproduced() if reproduced else self._passed()

        lines = ReplayText().lines(self._report(), self._scenario(), replay, True)

        assert lines[0] == "Quarantined: the script of SC-1.4-TECH-0042 is quarantined, no verdict is recorded."

    def test_a_degraded_and_quarantined_replay_prints_both_labels_before_the_result(self) -> None:
        lines = ReplayText().lines(self._report(), self._scenario(), self._passed(degraded=True), True)

        assert lines == [
            "Degraded: no test-environment contract, the script ran against a fresh data set.",
            "Quarantined: the script of SC-1.4-TECH-0042 is quarantined, no verdict is recorded.",
            "Not reproduced on this build: build-1.4.1.",
        ]

    @pytest.mark.parametrize("failed_then", [2, 7])
    def test_a_failed_line_out_of_range_is_named_by_its_index(self, failed_then: int) -> None:
        lines = ReplayText().lines(self._report(), self._scenario(), self._reproduced(failed_then), False)

        assert lines[1] == f"Failed: then line {failed_then}."

    def test_the_same_input_gives_the_same_lines_twice(self) -> None:
        text = ReplayText()
        replay = self._reproduced(degraded=True, evidence=["qa/runs/b.txt", "qa/runs/a.txt"])

        first = text.lines(self._report(), self._scenario(), replay, True)
        second = text.lines(self._report(), self._scenario(), replay, True)

        assert first == second
        assert replay.evidence == ["qa/runs/b.txt", "qa/runs/a.txt"]

    @pytest.mark.parametrize("reproduced", [True, False])
    def test_no_line_holds_a_backslash_a_date_or_a_colour_code(self, reproduced: bool) -> None:
        evidence = ["qa/runs/replay-1/response.txt"]
        replay = (
            self._reproduced(degraded=True, evidence=evidence)
            if reproduced
            else self._passed(degraded=True, evidence=evidence)
        )

        lines = ReplayText().lines(self._report(), self._scenario(), replay, True)

        assert lines
        for line in lines:
            assert "\\" not in line
            assert "\x1b" not in line
            assert re.search(r"\d{4}-\d{2}-\d{2}", line) is None
