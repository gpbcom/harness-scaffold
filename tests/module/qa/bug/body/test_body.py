from __future__ import annotations

from typing import List

import pytest

from hscaffold.model.module.qa.bug.bug import BugReport
from hscaffold.model.module.qa.enums import ContractName, FindingKind, Impact
from hscaffold.module.qa.bug.body.body import BugBody
from hscaffold.module.qa.contract.contract import FleetContract


class TestBugBody:
    @staticmethod
    def _report() -> BugReport:
        return BugReport.model_validate(FleetContract(ContractName.BUG_REPORT).example())

    @staticmethod
    def _sections(body: str) -> List[str]:
        return [line for line in body.splitlines() if line.startswith("## ")]

    def test_the_title_holds_the_fingerprint_the_severity_the_first_spec_ref_and_the_expected_text(self) -> None:
        title = BugBody().title(self._report())

        assert title == "bug-5c0d2f19a7e3b641 S1 UC-A1-04: The new line is refused and the order is unchanged"

    def test_the_expected_text_in_the_title_is_cut_to_the_maximum(self) -> None:
        report = self._report().model_copy(update={"expected": "x" * 200})

        title = BugBody().title(report)

        assert title.endswith(": " + "x" * BugBody.TITLE_CHARS_MAX)

    def test_only_the_first_line_of_the_expected_text_is_in_the_title(self) -> None:
        report = self._report().model_copy(update={"expected": "First line\nSecond line"})

        title = BugBody().title(report)

        assert title.endswith(": First line")

    def test_a_usability_issue_title_uses_its_impact(self) -> None:
        report = self._report().model_copy(
            update={
                "kind": FindingKind.USABILITY_ISSUE,
                "severity": None,
                "impact": Impact.HIGH,
                "fingerprint": "ux-5c0d2f19a7e3b641",
            }
        )

        title = BugBody().title(report)

        assert title.startswith("ux-5c0d2f19a7e3b641 high UC-A1-04: ")

    def test_a_report_without_spec_refs_uses_the_scenario_as_its_reference(self) -> None:
        report = self._report().model_copy(update={"spec_refs": []})

        title = BugBody().title(report)

        assert " SC-1.4-TECH-0042: " in title

    @pytest.mark.parametrize(
        "needle",
        [
            "The new line is refused and the order is unchanged",
            "> A closed order refuses new lines",
            "UC-A1-04",
            "The new line is added to the closed order",
            "field-technician",
            "1. Restore the company-small environment",
            "2. Sign in as the field technician",
            "3. Open a closed work order",
            "4. Add a line",
            "qa/scripts/1.4/test_sc_0042.py",
            "- qa/evidence/1.4/sc-1-4-tech-0042/response.txt",
            "R-A1-07",
            "SC-1.4-TECH-0042",
            "bug-5c0d2f19a7e3b641",
            "`hscaffold qa replay bug-5c0d2f19a7e3b641`",
        ],
    )
    def test_the_body_holds_what_the_report_says(self, needle: str) -> None:
        assert needle in BugBody().body(self._report())

    def test_the_body_sections_come_in_order(self) -> None:
        sections = self._sections(BugBody().body(self._report()))

        assert sections == [
            "## Expected",
            "## Actual",
            "## Steps",
            "## Script",
            "## Evidence",
            "## Rule and scenario",
            "## Fingerprint",
            "## Replay",
        ]

    def test_a_report_without_a_script_has_no_script_section(self) -> None:
        report = self._report().model_copy(update={"script": None})

        assert "## Script" not in BugBody().body(report)

    def test_a_report_without_a_quote_has_no_quote_line(self) -> None:
        report = self._report().model_copy(update={"quote": None})

        assert "> " not in BugBody().body(report)

    def test_an_intermittent_report_says_so(self) -> None:
        report = self._report().model_copy(update={"intermittent": True})

        assert "Intermittent: yes" in BugBody().body(report)

    def test_a_steady_report_does_not_say_intermittent(self) -> None:
        assert "Intermittent" not in BugBody().body(self._report())

    def test_the_body_has_lf_line_ends(self) -> None:
        assert "\r" not in BugBody().body(self._report())

    def test_a_left_out_path_is_followed_by_the_left_out_note(self) -> None:
        path = "qa/evidence/1.4/sc-1-4-tech-0042/response.txt"

        body = BugBody().body(self._report(), [path])

        assert f"- {path}{BugBody.LEFT_OUT}" in body

    def test_a_link_that_is_not_left_out_has_no_note(self) -> None:
        body = BugBody().body(self._report(), ["qa/evidence/other.png"])

        assert BugBody.LEFT_OUT not in body

    def test_the_labels_are_the_fingerprint_label_and_the_kind(self) -> None:
        assert BugBody().labels(self._report()) == ["qa-fp-bug-5c0d2f19a7e3b641", "bug"]

    def test_the_labels_use_the_given_prefix(self) -> None:
        labels = BugBody(label_prefix="fleet-").labels(self._report())

        assert labels == ["fleet-bug-5c0d2f19a7e3b641", "bug"]
