from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.activity.screen.exception import (
    SEActivityScreenDuplicatePerson,
    SEActivityScreenInvalidApprovals,
    SEActivityScreenInvalidDataAge,
    SEActivityScreenInvalidHostUnread,
    SEActivityScreenInvalidMayStart,
    SEActivityScreenInvalidPeople,
    SEActivityScreenInvalidProject,
    SEActivityScreenInvalidSource,
    SEActivityScreenInvalidTool,
    SEActivityScreenInvalidToolUnread,
    SEActivityScreenInvalidUnknown,
    SEActivityScreenInvalidWarnings,
    SEInvalidActivityScreenException,
)
from hscaffold.model.module.board.activity.screen.screen import ActivityScreen
from hscaffold.model.module.board.view.enums import BoardDataSource


class TestActivityScreen:
    REQUIRED: ClassVar[Dict[str, JsonValue]] = {"project": "harness-scaffold"}
    TICKET: ClassVar[Dict[str, JsonValue]] = {"roadmap-id": "T6.12", "title": "Work in progress", "state": "running"}
    PERSON: ClassVar[Dict[str, JsonValue]] = {"person-id": "ada", "name": "Ada Lovelace", "tickets": [TICKET]}
    UNKNOWN: ClassVar[Dict[str, JsonValue]] = {"account": "octocat", "ticket": {**TICKET, "roadmap-id": "T6.13"}}
    APPROVAL: ClassVar[Dict[str, JsonValue]] = {"kind": "plan", "ticket": "T5.19"}
    VALID: ClassVar[Dict[str, JsonValue]] = {
        **REQUIRED,
        "tool": "github",
        "source": "cache",
        "data_age_s": 30,
        "tool_unread": True,
        "host_unread": True,
        "people": [PERSON],
        "unknown": [UNKNOWN],
        "approvals": [APPROVAL],
        "may_start": ["T7.01"],
        "warnings": ["The tool could not be read."],
    }

    def test_defaults(self) -> None:
        screen = ActivityScreen.model_validate(self.REQUIRED)
        assert (screen.tool, screen.source, screen.data_age_s) == (None, BoardDataSource.FILES, None)
        assert (screen.tool_unread, screen.host_unread) == (False, False)
        assert (screen.people, screen.unknown, screen.approvals) == ([], [], [])
        assert (screen.may_start, screen.warnings) == ([], [])
        assert ActivityScreen.DATA_AGE_S_MIN == 0
        assert ActivityScreen.TICKET_ID_PATTERN == r"^T\d+\.\d+$"

    def test_full_valid_construction(self) -> None:
        screen = ActivityScreen.model_validate(
            {
                **self.VALID,
                "project": " harness-scaffold ",
                "tool": " github ",
                "source": BoardDataSource.LIVE,
                "data_age_s": 0,
                "may_start": [" T7.01 "],
                "warnings": [" Stale data. "],
            }
        )
        assert (screen.project, screen.tool, screen.source) == ("harness-scaffold", "github", BoardDataSource.LIVE)
        assert (screen.data_age_s, screen.tool_unread, screen.host_unread) == (0, True, True)
        assert [person.person_id for person in screen.people] == ["ada"]
        assert [line.account for line in screen.unknown] == ["octocat"]
        assert [line.ticket for line in screen.approvals] == ["T5.19"]
        assert (screen.may_start, screen.warnings) == (["T7.01"], ["Stale data."])

    @pytest.mark.parametrize(
        "field",
        [
            "tool",
            "source",
            "data_age_s",
            "tool_unread",
            "host_unread",
            "people",
            "unknown",
            "approvals",
            "may_start",
            "warnings",
        ],
    )
    def test_none_becomes_the_default(self, field: str) -> None:
        screen = ActivityScreen.model_validate({**self.REQUIRED, field: None})
        assert screen == ActivityScreen.model_validate(self.REQUIRED)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("project", None, SEActivityScreenInvalidProject),
            ("project", "", SEActivityScreenInvalidProject),
            ("project", "   ", SEActivityScreenInvalidProject),
            ("project", 3, SEActivityScreenInvalidProject),
            ("tool", "", SEActivityScreenInvalidTool),
            ("tool", "   ", SEActivityScreenInvalidTool),
            ("tool", 3, SEActivityScreenInvalidTool),
            ("source", "disk", SEActivityScreenInvalidSource),
            ("source", "FILES", SEActivityScreenInvalidSource),
            ("source", 3, SEActivityScreenInvalidSource),
            ("data_age_s", -1, SEActivityScreenInvalidDataAge),
            ("data_age_s", True, SEActivityScreenInvalidDataAge),
            ("data_age_s", 1.5, SEActivityScreenInvalidDataAge),
            ("data_age_s", "30", SEActivityScreenInvalidDataAge),
            ("tool_unread", 1, SEActivityScreenInvalidToolUnread),
            ("tool_unread", "true", SEActivityScreenInvalidToolUnread),
            ("host_unread", 0, SEActivityScreenInvalidHostUnread),
            ("host_unread", "false", SEActivityScreenInvalidHostUnread),
            ("people", "ada", SEActivityScreenInvalidPeople),
            ("people", ["ada"], SEActivityScreenInvalidPeople),
            ("unknown", "octocat", SEActivityScreenInvalidUnknown),
            ("unknown", [3], SEActivityScreenInvalidUnknown),
            ("approvals", "plan", SEActivityScreenInvalidApprovals),
            ("approvals", [3], SEActivityScreenInvalidApprovals),
            ("may_start", "T7.01", SEActivityScreenInvalidMayStart),
            ("may_start", [""], SEActivityScreenInvalidMayStart),
            ("may_start", ["E7.1"], SEActivityScreenInvalidMayStart),
            ("may_start", [701], SEActivityScreenInvalidMayStart),
            ("warnings", "Stale data.", SEActivityScreenInvalidWarnings),
            ("warnings", [""], SEActivityScreenInvalidWarnings),
            ("warnings", ["   "], SEActivityScreenInvalidWarnings),
            ("warnings", [3], SEActivityScreenInvalidWarnings),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ActivityScreen.model_validate({**self.VALID, field: bad})

    def test_a_person_listed_twice_is_refused(self) -> None:
        with pytest.raises(SEActivityScreenDuplicatePerson):
            ActivityScreen.model_validate({**self.VALID, "people": [self.PERSON, {**self.PERSON, "name": "Grace"}]})

    @pytest.mark.parametrize(
        ("held", "unknown_lines", "expected"),
        [
            ([], 0, 0),
            ([0], 0, 0),
            ([2, 1], 0, 3),
            ([], 2, 2),
            ([2, 0], 1, 3),
        ],
    )
    def test_the_claim_count_adds_the_lines_of_every_person_and_the_unknown_lines(
        self, held: List[int], unknown_lines: int, expected: int
    ) -> None:
        people = [
            {
                "person-id": f"person-{person}",
                "name": f"Person {person}",
                "tickets": [{**self.TICKET, "roadmap-id": f"T{person + 1}.{line:02d}"} for line in range(count)],
            }
            for person, count in enumerate(held)
        ]
        screen = ActivityScreen.model_validate(
            {**self.REQUIRED, "people": people, "unknown": [self.UNKNOWN] * unknown_lines}
        )
        assert screen.claim_count() == expected

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ActivityScreen.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        screen = ActivityScreen.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            screen.project = "other"

    def test_round_trip(self) -> None:
        screen = ActivityScreen.model_validate(self.VALID)
        dumped = screen.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {
            "project",
            "tool",
            "source",
            "data-age-s",
            "tool-unread",
            "host-unread",
            "people",
            "unknown",
            "approvals",
            "may-start",
            "warnings",
        }
        assert dumped["people"][0]["person-id"] == "ada"
        assert ActivityScreen.model_validate(dumped) == screen

    @pytest.mark.parametrize(
        "exception",
        [
            SEActivityScreenDuplicatePerson,
            SEActivityScreenInvalidApprovals,
            SEActivityScreenInvalidDataAge,
            SEActivityScreenInvalidHostUnread,
            SEActivityScreenInvalidMayStart,
            SEActivityScreenInvalidPeople,
            SEActivityScreenInvalidProject,
            SEActivityScreenInvalidSource,
            SEActivityScreenInvalidTool,
            SEActivityScreenInvalidToolUnread,
            SEActivityScreenInvalidUnknown,
            SEActivityScreenInvalidWarnings,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidActivityScreenException)
        assert issubclass(SEInvalidActivityScreenException, SEInvalidModelException)
