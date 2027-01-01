from __future__ import annotations

# Standard library imports
import json

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.verdict.count.kind.exception import (
    SEFindingCountsInvalidCounts,
    SEInvalidFindingCountsException,
)
from hscaffold.model.module.qa.verdict.count.kind.kind import FindingCounts

KEYS = [kind.value for kind in FindingKind]


class TestFindingCounts:
    def test_defaults(self) -> None:
        counts = FindingCounts()
        assert (
            counts.bug,
            counts.usability_issue,
            counts.ambiguity,
            counts.test_defect,
            counts.not_yet_delivered,
        ) == (None, None, None, None, None)
        assert counts.model_dump() == {}

    def test_full_valid_construction(self) -> None:
        counts = FindingCounts(
            bug=[CountEntry(key="S1", count=0), CountEntry(key="S2", count=3)],
            usability_issue=[CountEntry(key="low", count=1)],
            ambiguity=[CountEntry(key="unrated", count=2)],
            test_defect=[CountEntry(key="unrated", count=4)],
            not_yet_delivered=[],
        )
        assert counts.bug == [CountEntry(key="S1", count=0), CountEntry(key="S2", count=3)]
        assert counts.usability_issue == [CountEntry(key="low", count=1)]
        assert counts.ambiguity == [CountEntry(key="unrated", count=2)]
        assert counts.test_defect == [CountEntry(key="unrated", count=4)]
        assert counts.not_yet_delivered == []

    def test_mappings_and_lists_of_mappings_are_read_as_entries(self) -> None:
        counts = FindingCounts.model_validate(
            {"bug": {"S1": 0}, "ambiguity": [{"key": "unrated", "count": 2}], "not_yet_delivered": {}}
        )

        assert counts.bug == [CountEntry(key="S1", count=0)]
        assert counts.ambiguity == [CountEntry(key="unrated", count=2)]
        assert counts.not_yet_delivered == []

    def test_none_becomes_the_default(self) -> None:
        counts = FindingCounts.model_validate({key: None for key in KEYS})
        assert counts == FindingCounts()

    @pytest.mark.parametrize("key", KEYS)
    @pytest.mark.parametrize(
        "bad",
        [
            3,
            "S1",
            ["S1"],
            [{"key": "S1"}],
            {"S1": -1},
            {"S1": True},
            {"S1": "1"},
            [{"key": "S1", "count": 1}, {"key": "S1", "count": 2}],
        ],
    )
    def test_rejects_bad_values(self, key: str, bad: JsonValue) -> None:
        with pytest.raises(SEFindingCountsInvalidCounts):
            FindingCounts.model_validate({key: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FindingCounts.model_validate({"colour": {"unrated": 1}})

    def test_round_trip(self) -> None:
        text = '{"bug":{"S4":2,"S1":1},"usability-issue":{"low":1},"not-yet-delivered":{}}'
        counts = FindingCounts.model_validate_json(text)
        assert counts.model_dump_json() == text
        assert counts.model_dump(mode="json", by_alias=True) == json.loads(text)
        assert FindingCounts.model_validate(counts.model_dump()) == counts

    @pytest.mark.parametrize("kind", list(FindingKind))
    def test_counts_for_answers_the_entries_of_its_kind(self, kind: FindingKind) -> None:
        counts = FindingCounts.model_validate({kind.value: {"unrated": 1}})
        assert counts.counts_for(kind) == [CountEntry(key="unrated", count=1)]

    @pytest.mark.parametrize("kind", list(FindingKind))
    def test_counts_for_an_absent_kind_is_empty(self, kind: FindingKind) -> None:
        assert FindingCounts().counts_for(kind) == []

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            FindingCounts().bug = []

    def test_the_exceptions_derive_from_the_model_base(self) -> None:
        assert issubclass(SEFindingCountsInvalidCounts, SEInvalidFindingCountsException)
        assert issubclass(SEInvalidFindingCountsException, SEInvalidModelException)
