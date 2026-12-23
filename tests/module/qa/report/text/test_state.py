from __future__ import annotations

from typing import Callable, Dict, List, Optional, Union

import pytest
from pydantic import BaseModel, JsonValue

from hscaffold.model.module.qa.bug.filing.entry.entry import FilingEntry
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus, SinkKind
from hscaffold.model.module.qa.bug.filing.summary.summary import FilingSummary
from hscaffold.model.module.qa.enums import FindingKind, ReleaseStatus
from hscaffold.model.module.qa.verdict.verdict import RunVerdict
from hscaffold.module.qa.report.text.text import RunReportText

MakeVerdict = Callable[[Dict[str, Union[JsonValue, BaseModel]]], RunVerdict]
MakeEntry = Callable[..., FilingEntry]
MakeSummary = Callable[..., FilingSummary]

REPORT_PATH = "runs/1.4-7c21e0a94b1f-a1/REPORT.md"
HEADER = "QA run 1.4-7c21e0a94b1f-a1  degraded: no"
LAST = f"Full report: {REPORT_PATH}"


def lines_of(verdict: RunVerdict, summary: Optional[FilingSummary]) -> List[str]:
    return RunReportText().render(verdict, summary, REPORT_PATH).split("\n")


class TestState:
    def test_an_empty_run_names_the_release_and_passes_with_nothing_to_test(self, make_verdict: MakeVerdict) -> None:
        empty = make_verdict(
            {
                "persona_verdicts": {},
                "script_results": [],
                "release_status": ReleaseStatus.PASS,
                "counts": {},
                "cost": None,
            }
        )

        assert lines_of(empty, None) == [
            HEADER,
            "Release status: PASS (nothing to test)",
            "No scenario for release 1.4: the manifest lists no new item.",
            LAST,
        ]

    def test_a_partial_run_marks_the_status_and_the_provisional_persona(
        self, verdict: RunVerdict, summary: FilingSummary
    ) -> None:
        partial = verdict.model_copy(update={"provisional": ["field-technician"]})

        lines = lines_of(partial, summary)

        assert "Release status: BLOCKED (verdicts provisional)" in lines
        assert "  field-technician  NOT USABLE PROVISIONAL" in lines
        assert "  office-clerk  USABLE WITH WORKAROUNDS" in lines

    def test_an_aborted_run_lists_no_finding_and_stops_at_the_report_path(
        self, verdict: RunVerdict, summary: FilingSummary
    ) -> None:
        aborted = verdict.model_copy(update={"release_status": ReleaseStatus.ABORTED})

        assert lines_of(aborted, summary) == [
            HEADER,
            "Release status: ABORTED",
            "No finding is listed.",
            LAST,
        ]

    def test_a_run_that_reached_the_cap_says_how_many_items_were_filed(
        self, verdict: RunVerdict, make_entry: MakeEntry, make_summary: MakeSummary
    ) -> None:
        entries = [
            make_entry("bug", 1, FilingStatus.FILED),
            make_entry("bug", 2, FilingStatus.FILED),
            make_entry("bug", 3, FilingStatus.HELD, remote=None),
            make_entry("bug", 4, FilingStatus.HELD, remote=None),
            make_entry("bug", 5, FilingStatus.HELD, remote=None),
        ]

        lines = lines_of(verdict, make_summary(entries, cap=2))

        assert "Filed 2 of 5 new items (cap reached): the rest are in the ledger" in lines
        assert not [line for line in lines if line.startswith("Filed through")]

    def test_the_file_sink_is_named_in_the_filed_line(
        self, verdict: RunVerdict, filed_bug: FilingEntry, make_summary: MakeSummary
    ) -> None:
        summary = make_summary([filed_bug], tool="file sink", sink=SinkKind.FILE)

        lines = lines_of(verdict, summary)

        assert "Filed through file sink (cap 50, 1 filed, cap not reached)" in lines

    def test_a_dry_run_says_the_tool_was_not_called_below_the_filed_line(
        self, verdict: RunVerdict, filed_bug: FilingEntry, make_summary: MakeSummary
    ) -> None:
        lines = lines_of(verdict, make_summary([filed_bug], dry_run=True))

        at = lines.index("Filed through GitHub Issues (cap 50, 1 filed, cap not reached)")
        assert lines[at + 1] == "Dry run: the project-management tool was not called."

    def test_an_interrupted_filing_tells_the_person_to_run_the_report_again(
        self, verdict: RunVerdict, filed_bug: FilingEntry, make_summary: MakeSummary
    ) -> None:
        lines = lines_of(verdict, make_summary([filed_bug], interrupted=True))

        assert "The filing stopped: the tool did not answer. Run the report again to file the rest." in lines
        assert "Dry run: the project-management tool was not called." not in lines

    def test_an_unclassified_item_is_listed_as_refused(
        self, verdict: RunVerdict, filed_bug: FilingEntry, make_summary: MakeSummary, unclassified: List[str]
    ) -> None:
        lines = lines_of(verdict, make_summary([filed_bug], unclassified=unclassified))

        assert "  Unclassified (refused): #2: SEJudgeRefusal" in lines

    def test_a_wont_fix_finding_is_not_reopened(
        self, verdict: RunVerdict, wont_fix_bug: FilingEntry, make_summary: MakeSummary
    ) -> None:
        lines = lines_of(verdict, make_summary([wont_fix_bug]))

        assert "  bug-0000000000001111  won't fix: not reopened" in lines
        assert "       replay: hscaffold qa replay bug-0000000000001111" not in lines

    def test_a_duplicate_finding_is_not_reopened(
        self, verdict: RunVerdict, duplicate_bug: FilingEntry, make_summary: MakeSummary
    ) -> None:
        lines = lines_of(verdict, make_summary([duplicate_bug]))

        assert "  bug-0000000000002222  duplicate: not reopened" in lines

    @pytest.mark.parametrize("cost", [None, {}])
    def test_a_run_without_cost_says_it_was_not_recorded(
        self, make_verdict: MakeVerdict, summary: FilingSummary, cost: JsonValue
    ) -> None:
        lines = lines_of(make_verdict({"cost": cost}), summary)

        assert lines[-2:] == ["Cost by stage: not recorded", LAST]

    @pytest.mark.parametrize(
        ("status", "new", "seen"),
        [
            (FilingStatus.FILED, 1, 0),
            (FilingStatus.HELD, 1, 0),
            (FilingStatus.UNFILED, 1, 0),
            (FilingStatus.SEEN_AGAIN, 0, 1),
            (FilingStatus.REOPENED, 0, 1),
            (FilingStatus.NOT_FILED, 0, 0),
            (FilingStatus.WONT_FIX, 0, 0),
            (FilingStatus.DUPLICATE, 0, 0),
        ],
    )
    def test_the_counts_of_a_bug_follow_the_status_of_its_entry(
        self,
        verdict: RunVerdict,
        make_entry: MakeEntry,
        make_summary: MakeSummary,
        status: FilingStatus,
        new: int,
        seen: int,
    ) -> None:
        entry = make_entry("bug", 7, status)

        lines = lines_of(verdict, make_summary([entry]))

        assert f"  bug  {new}  {seen}" in lines

    @pytest.mark.parametrize("kind", [FindingKind.TEST_DEFECT, FindingKind.NOT_YET_DELIVERED])
    def test_a_not_filed_entry_counts_as_new_for_the_kinds_that_are_never_filed(
        self, verdict: RunVerdict, make_entry: MakeEntry, make_summary: MakeSummary, kind: FindingKind
    ) -> None:
        entry = make_entry("td", 7, FilingStatus.NOT_FILED, kind=kind, severity=None, remote=None)
        words = {FindingKind.TEST_DEFECT: "test defect (not filed)", FindingKind.NOT_YET_DELIVERED: "not yet delivered"}

        lines = lines_of(verdict, make_summary([entry]))

        assert f"  {words[kind]}  1  0" in lines

    def test_without_a_summary_the_counts_come_from_the_verdict(self, make_verdict: MakeVerdict) -> None:
        counted = make_verdict(
            {
                "counts": {
                    FindingKind.BUG: {"S1": 2, "S2": 1},
                    FindingKind.USABILITY_ISSUE: {"high": 1},
                },
                "cost": None,
            }
        )

        lines = lines_of(counted, None)

        assert "  bug  3  0" in lines
        assert "  usability issue  1  0" in lines
        assert "  ambiguity  0  0" in lines
        assert not [line for line in lines if line.startswith(("Filed", "Dry run"))]

    @pytest.mark.parametrize(
        ("count", "text"),
        [(0, "0"), (999, "999"), (1000, "1k"), (1999, "1k"), (12000, "12k")],
    )
    def test_tokens_are_written_in_thousands_from_one_thousand(self, count: int, text: str) -> None:
        assert RunReportText().tokens(count) == text

    @pytest.mark.parametrize(
        ("status", "word"),
        [
            (ReleaseStatus.PASS, "PASS"),
            (ReleaseStatus.PASS_WITH_FINDINGS, "PASS WITH FINDINGS"),
            (ReleaseStatus.BLOCKED, "BLOCKED"),
            (ReleaseStatus.ABORTED, "ABORTED"),
        ],
    )
    def test_each_release_status_has_its_word(self, status: ReleaseStatus, word: str) -> None:
        assert RunReportText.STATUS_WORDS[status] == word

    def test_a_listed_item_is_kept_with_its_replay_line_when_reopened(
        self, verdict: RunVerdict, make_entry: MakeEntry, make_summary: MakeSummary
    ) -> None:
        entry = make_entry("bug", 9, FilingStatus.REOPENED)

        lines = lines_of(verdict, make_summary([entry]))

        at = lines.index("  bug-0000000000000009  S1  UC-F1-04  Quote total is wrong  #12")
        assert lines[at + 1] == "       replay: hscaffold qa replay bug-0000000000000009"

    def test_a_held_item_is_counted_but_not_listed(
        self, verdict: RunVerdict, held_bug: FilingEntry, make_summary: MakeSummary
    ) -> None:
        lines = lines_of(verdict, make_summary([held_bug], cap=1))

        assert not [line for line in lines if "bug-000000000000eeee" in line]
        assert "Filed 0 of 1 new items (cap reached): the rest are in the ledger" in lines
