from __future__ import annotations

import re
from typing import Callable, Dict, List, Union

from pydantic import BaseModel, JsonValue

from hscaffold.model.module.qa.bug.filing.summary.summary import FilingSummary
from hscaffold.model.module.qa.verdict.coverage.coverage import VerdictCoverage
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.report.text.text import RunReportText

MakeVerdict = Callable[[Dict[str, Union[JsonValue, BaseModel]]], RunVerdict]
REPORT_PATH = "runs/1.4-7c21e0a94b1f-a1/REPORT.md"

BOX_CHARACTERS = re.compile("[\u2500-\u257f]")

DONE_LINES: List[str] = [
    "QA run 1.4-7c21e0a94b1f-a1  degraded: no",
    "Release status: BLOCKED",
    "Personas",
    "  field-technician  NOT USABLE",
    "  office-clerk  USABLE WITH WORKAROUNDS",
    "Findings  new  seen again",
    "  bug  1  1",
    "  usability issue  1  0",
    "  ambiguity  0  0",
    "  test defect (not filed)  1  0",
    "  not yet delivered  0  0",
    "Coverage  specification 88% (22/25)",
    "Filed through GitHub Issues (cap 50, 2 filed, cap not reached)",
    "  bug-000000000000aaaa  S1  UC-F1-04  Quote total is wrong  #12",
    "       replay: hscaffold qa replay bug-000000000000aaaa",
    "  bug-000000000000cccc  S2  UC-F1-04  Totals drift  #7",
    "       replay: hscaffold qa replay bug-000000000000cccc",
    "  ux-000000000000bbbb  -  -  The save button hides  #13",
    "       replay: hscaffold qa replay ux-000000000000bbbb",
    "Cost by stage  tokens  model-a  model-b",
    "  judge  4k  2k  1k",
    "  run  12k  12k  -",
    f"Full report: {REPORT_PATH}",
]


class TestDone:
    def test_the_done_report_has_these_lines_in_this_order(self, verdict: RunVerdict, summary: FilingSummary) -> None:
        text = RunReportText().render(verdict, summary, REPORT_PATH)

        assert text.split("\n") == DONE_LINES

    def test_the_text_has_no_final_newline(self, verdict: RunVerdict, summary: FilingSummary) -> None:
        text = RunReportText().render(verdict, summary, REPORT_PATH)

        assert not text.endswith("\n")

    def test_the_text_holds_no_colour_code(self, verdict: RunVerdict, summary: FilingSummary) -> None:
        text = RunReportText().render(verdict, summary, REPORT_PATH)

        assert "\x1b" not in text

    def test_the_text_holds_no_box_character(self, verdict: RunVerdict, summary: FilingSummary) -> None:
        text = RunReportText().render(verdict, summary, REPORT_PATH)

        assert BOX_CHARACTERS.search(text) is None

    def test_the_report_ends_with_the_path_it_was_given(self, verdict: RunVerdict, summary: FilingSummary) -> None:
        text = RunReportText().render(verdict, summary, "elsewhere/REPORT.md")

        assert text.split("\n")[-1] == "Full report: elsewhere/REPORT.md"

    def test_a_degraded_run_says_so_in_the_first_line(self, make_verdict: MakeVerdict, summary: FilingSummary) -> None:
        degraded = make_verdict({"degraded": True})

        text = RunReportText().render(degraded, summary, REPORT_PATH)

        assert text.split("\n")[0] == "QA run 1.4-7c21e0a94b1f-a1  degraded: yes"

    def test_the_coverage_is_zero_when_nothing_is_delivered(
        self, make_verdict: MakeVerdict, summary: FilingSummary
    ) -> None:
        none_delivered = make_verdict({"coverage": VerdictCoverage(covered=0, delivered=0)})

        text = RunReportText().render(none_delivered, summary, REPORT_PATH)

        assert "Coverage  specification 0% (0/0)" in text.split("\n")
