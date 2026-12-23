from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.bug.filing.entry.entry import FilingEntry
from hscaffold.model.module.qa.bug.filing.enums import FilingStatus, SinkKind
from hscaffold.model.module.qa.bug.filing.summary.exception import (
    SEFilingSummaryCapExceeded,
    SEFilingSummaryCapMismatch,
    SEFilingSummaryInvalidCap,
    SEFilingSummaryInvalidCapReached,
    SEFilingSummaryInvalidDryRun,
    SEFilingSummaryInvalidEntries,
    SEFilingSummaryInvalidInterrupted,
    SEFilingSummaryInvalidSink,
    SEFilingSummaryInvalidTool,
    SEFilingSummaryInvalidUnclassified,
    SEInvalidFilingSummaryException,
)
from hscaffold.model.module.qa.bug.filing.summary.summary import FilingSummary


def an_entry_data(number: int, status: str = "filed") -> Dict[str, JsonValue]:
    fingerprint = f"bug-{number:016x}"
    return {
        "fingerprint": fingerprint,
        "kind": "bug",
        "status": status,
        "title": f"Bug {number}",
        "replay": f"hscaffold qa replay {fingerprint}",
    }


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "sink": "tool",
        "tool": "Jira",
        "cap": 5,
        "cap-reached": False,
    }
    data.update(changes)
    return data


def a_summary(**changes: JsonValue) -> FilingSummary:
    return FilingSummary.model_validate(a_data(**changes))


class TestFilingSummary:
    def test_defaults(self) -> None:
        summary = a_summary()
        assert summary.dry_run is False
        assert summary.interrupted is False
        assert summary.entries == []
        assert summary.unclassified == []
        assert summary.filed_count == 0
        assert summary.new_count == 0
        assert FilingSummary.CAP_MIN == 1

    def test_full_valid_construction(self) -> None:
        summary = FilingSummary(
            sink=SinkKind.FILE,
            tool="file sink",
            cap=2,
            cap_reached=True,
            dry_run=True,
            interrupted=True,
            entries=[
                FilingEntry.model_validate(an_entry_data(1, "filed")),
                FilingEntry.model_validate(an_entry_data(2, "held")),
            ],
            unclassified=["#3: SEBugReportInvalidKind"],
        )
        assert summary.sink is SinkKind.FILE
        assert summary.tool == "file sink"
        assert summary.cap == 2
        assert summary.cap_reached is True
        assert summary.dry_run is True
        assert summary.interrupted is True
        assert [entry.status for entry in summary.entries] == [FilingStatus.FILED, FilingStatus.HELD]
        assert summary.unclassified == ["#3: SEBugReportInvalidKind"]

    @pytest.mark.parametrize(
        ("field", "default"),
        [("dry-run", False), ("interrupted", False), ("entries", []), ("unclassified", [])],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        summary = a_summary(**{field: None})
        assert getattr(summary, field.replace("-", "_")) == default

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("sink", "cloud", SEFilingSummaryInvalidSink),
            ("sink", 3, SEFilingSummaryInvalidSink),
            ("sink", True, SEFilingSummaryInvalidSink),
            ("sink", None, SEFilingSummaryInvalidSink),
            ("tool", "", SEFilingSummaryInvalidTool),
            ("tool", "   ", SEFilingSummaryInvalidTool),
            ("tool", 3, SEFilingSummaryInvalidTool),
            ("tool", True, SEFilingSummaryInvalidTool),
            ("tool", None, SEFilingSummaryInvalidTool),
            ("cap", 0, SEFilingSummaryInvalidCap),
            ("cap", -1, SEFilingSummaryInvalidCap),
            ("cap", True, SEFilingSummaryInvalidCap),
            ("cap", "5", SEFilingSummaryInvalidCap),
            ("cap", None, SEFilingSummaryInvalidCap),
            ("cap-reached", "yes", SEFilingSummaryInvalidCapReached),
            ("cap-reached", 1, SEFilingSummaryInvalidCapReached),
            ("cap-reached", None, SEFilingSummaryInvalidCapReached),
            ("dry-run", "yes", SEFilingSummaryInvalidDryRun),
            ("dry-run", 1, SEFilingSummaryInvalidDryRun),
            ("interrupted", "yes", SEFilingSummaryInvalidInterrupted),
            ("interrupted", 1, SEFilingSummaryInvalidInterrupted),
            ("entries", "none", SEFilingSummaryInvalidEntries),
            ("entries", [3], SEFilingSummaryInvalidEntries),
            ("entries", [{"fingerprint": "bad"}], SEFilingSummaryInvalidEntries),
            ("unclassified", "text", SEFilingSummaryInvalidUnclassified),
            ("unclassified", [""], SEFilingSummaryInvalidUnclassified),
            ("unclassified", [3], SEFilingSummaryInvalidUnclassified),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_summary(**{field: bad})

    def test_two_entries_with_one_fingerprint_are_refused(self) -> None:
        with pytest.raises(SEFilingSummaryInvalidEntries):
            a_summary(entries=[an_entry_data(1), an_entry_data(1, "held")])

    def test_a_cap_reached_without_a_held_entry_is_refused(self) -> None:
        changes: Dict[str, JsonValue] = {"cap-reached": True, "entries": [an_entry_data(1)]}
        with pytest.raises(SEFilingSummaryCapMismatch):
            a_summary(**changes)

    def test_a_held_entry_with_the_cap_not_reached_is_refused(self) -> None:
        with pytest.raises(SEFilingSummaryCapMismatch):
            a_summary(entries=[an_entry_data(1, "held")])

    def test_a_cap_reached_with_a_held_entry_loads(self) -> None:
        changes: Dict[str, JsonValue] = {
            "cap": 1,
            "cap-reached": True,
            "entries": [an_entry_data(1), an_entry_data(2, "held")],
        }
        summary = a_summary(**changes)
        assert summary.cap_reached is True

    def test_more_filed_entries_than_the_cap_are_refused(self) -> None:
        with pytest.raises(SEFilingSummaryCapExceeded):
            a_summary(cap=1, entries=[an_entry_data(1), an_entry_data(2)])

    def test_the_counts_follow_the_statuses(self) -> None:
        changes: Dict[str, JsonValue] = {
            "cap": 5,
            "cap-reached": True,
            "entries": [
                an_entry_data(1, "filed"),
                an_entry_data(2, "held"),
                an_entry_data(3, "unfiled"),
                an_entry_data(4, "duplicate"),
                an_entry_data(5, "seen-again"),
                an_entry_data(6, "not-filed"),
            ],
        }
        summary = a_summary(**changes)
        assert summary.filed_count == 1
        assert summary.new_count == 3

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_summary().cap = 9

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_summary(colour="red")

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        bases: List[type] = [SEFilingSummaryCapExceeded, SEFilingSummaryCapMismatch, SEFilingSummaryInvalidCap]
        for exception in bases:
            assert issubclass(exception, SEInvalidFilingSummaryException)
        assert issubclass(SEInvalidFilingSummaryException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        changes: Dict[str, JsonValue] = {
            "dry-run": True,
            "entries": [an_entry_data(1)],
            "unclassified": ["#2: SEBugReportInvalidKind"],
        }
        summary = a_summary(**changes)
        dumped = summary.model_dump(by_alias=True)
        assert dumped["cap-reached"] is False
        assert dumped["dry-run"] is True
        assert FilingSummary.model_validate(dumped) == summary
        assert FilingSummary.model_validate_json(summary.model_dump_json(by_alias=True)) == summary
