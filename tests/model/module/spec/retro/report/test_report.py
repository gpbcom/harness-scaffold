from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.spec.retro.note.note import RetroNote
from hscaffold.model.module.spec.retro.report.enums import RetroRole
from hscaffold.model.module.spec.retro.report.exception import (
    SERetroReportInvalidNotes,
    SERetroReportInvalidOwner,
    SERetroReportInvalidRole,
)
from hscaffold.model.module.spec.retro.report.report import RetroReport


class TestRetroReport:
    VALID: ClassVar[Dict[str, JsonValue]] = {"owner": "F4", "role": "reviewer"}
    LISTS: ClassVar[Dict[str, str]] = {
        "probable-bugs": "probable_bugs",
        "unsourced-facts": "unsourced_facts",
        "open-questions": "open_questions",
        "remaining": "remaining",
        "harness-problems": "harness_problems",
    }

    def _with(self, **changes: JsonValue) -> Dict[str, JsonValue]:
        return {**self.VALID, **changes}

    def test_defaults(self) -> None:
        report = RetroReport.model_validate(self.VALID)

        assert report.owner == "F4"
        assert report.role is RetroRole.REVIEWER
        assert report.probable_bugs is None
        assert report.unsourced_facts is None
        assert report.open_questions is None
        assert report.remaining is None
        assert report.harness_problems is None

    def test_full_valid_construction(self) -> None:
        note: Dict[str, JsonValue] = {"source": "UC-F4-07", "text": " a\nb "}
        aliased = RetroReport.model_validate(
            {
                "owner": " T04 ",
                "role": "writer",
                "probable-bugs": [note],
                "unsourced-facts": [note],
                "open-questions": [note],
                "remaining": [note],
                "harness-problems": [note],
            }
        )
        by_name = RetroReport.model_validate(
            {
                "owner": "T04",
                "role": RetroRole.WRITER,
                "probable_bugs": [note],
                "unsourced_facts": [note],
                "open_questions": [note],
                "remaining": [note],
                "harness_problems": [note],
            }
        )

        assert aliased == by_name
        assert aliased.owner == "T04"
        assert aliased.role is RetroRole.WRITER
        assert aliased.probable_bugs == [RetroNote(source="UC-F4-07", text="a b")]

    def test_an_owner_may_be_unowned(self) -> None:
        assert RetroReport.model_validate(self._with(owner="unowned")).owner == "unowned"

    @pytest.mark.parametrize(
        "key", ["probable-bugs", "unsourced-facts", "open-questions", "remaining", "harness-problems"]
    )
    def test_an_absent_list_stays_none_and_an_empty_one_stays_empty(self, key: str) -> None:
        absent = RetroReport.model_validate(self.VALID)
        empty = RetroReport.model_validate(self._with(**{key: []}))
        name = self.LISTS[key]

        assert getattr(absent, name) is None
        assert getattr(empty, name) == []
        assert absent != empty

    @pytest.mark.parametrize(
        "key", ["probable-bugs", "unsourced-facts", "open-questions", "remaining", "harness-problems"]
    )
    def test_none_becomes_the_default(self, key: str) -> None:
        report = RetroReport.model_validate(self._with(**{key: None}))

        assert getattr(report, self.LISTS[key]) is None

    @pytest.mark.parametrize(
        "key", ["probable-bugs", "unsourced-facts", "open-questions", "remaining", "harness-problems"]
    )
    def test_kebab_case_keys_are_read(self, key: str) -> None:
        note: Dict[str, JsonValue] = {"source": "BR-F4-04", "text": "x"}
        notes: List[JsonValue] = [note]
        report = RetroReport.model_validate(self._with(**{key: notes}))

        assert getattr(report, self.LISTS[key]) == [RetroNote(source="BR-F4-04", text="x")]

    @pytest.mark.parametrize(
        ("values", "exception"),
        [
            ({"owner": ""}, SERetroReportInvalidOwner),
            ({"owner": "  "}, SERetroReportInvalidOwner),
            ({"owner": True}, SERetroReportInvalidOwner),
            ({"owner": 4}, SERetroReportInvalidOwner),
            ({"owner": "X9"}, SERetroReportInvalidOwner),
            ({"owner": "F"}, SERetroReportInvalidOwner),
            ({"role": "editor"}, SERetroReportInvalidRole),
            ({"role": ""}, SERetroReportInvalidRole),
            ({"role": True}, SERetroReportInvalidRole),
            ({"probable-bugs": "none"}, SERetroReportInvalidNotes),
            ({"unsourced-facts": "none"}, SERetroReportInvalidNotes),
            ({"open-questions": [3]}, SERetroReportInvalidNotes),
            ({"remaining": True}, SERetroReportInvalidNotes),
            ({"harness-problems": ["text"]}, SERetroReportInvalidNotes),
        ],
    )
    def test_rejects_bad_values(self, values: Dict[str, JsonValue], exception: type) -> None:
        with pytest.raises(exception):
            RetroReport.model_validate(self._with(**values))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            RetroReport.model_validate(self._with(colour="red"))

    def test_round_trip(self) -> None:
        notes: List[JsonValue] = [{"source": "UC-F4-07", "text": "x"}]
        report = RetroReport.model_validate(self._with(**{"probable-bugs": notes, "remaining": []}))

        dumped = report.model_dump(by_alias=True)

        assert dumped["probable-bugs"] == [RetroNote(source="UC-F4-07", text="x").model_dump()]
        assert dumped["remaining"] == []
        assert dumped["open-questions"] is None
        assert RetroReport.model_validate(dumped) == report
