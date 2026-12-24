from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.ticket.exception import (
    SEActivityTicketLineInvalidClaimAgeS,
    SEActivityTicketLineInvalidIdleLeftS,
    SEActivityTicketLineInvalidLink,
    SEActivityTicketLineInvalidRoadmapId,
    SEActivityTicketLineInvalidState,
    SEActivityTicketLineInvalidTitle,
    SEInvalidActivityTicketLineException,
)
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine
from hscaffold.model.module.board.view.link.link import BoardLink


class TestActivityTicketLine:
    REQUIRED: ClassVar[Dict[str, JsonValue]] = {
        "roadmap_id": "T6.12",
        "title": "Work in progress",
        "state": "running",
    }
    VALID: ClassVar[Dict[str, JsonValue]] = {
        **REQUIRED,
        "claim_age_s": 3600,
        "idle_left_s": 120,
        "link": {"cell": "found", "pull-request": 212},
    }

    def test_defaults(self) -> None:
        line = ActivityTicketLine.model_validate(self.REQUIRED)
        assert (line.claim_age_s, line.idle_left_s, line.link) == (None, None, BoardLink())
        assert (ActivityTicketLine.CLAIM_AGE_S_MIN, ActivityTicketLine.IDLE_LEFT_S_MIN) == (0, 0)
        assert ActivityTicketLine.TICKET_ID_PATTERN == r"^T\d+\.\d+$"

    def test_full_valid_construction(self) -> None:
        line = ActivityTicketLine(
            roadmap_id=" T6.12 ",
            title=" Work in progress ",
            state=TicketState.IN_REVIEW,
            claim_age_s=0,
            idle_left_s=0,
            link=BoardLink(branch="feature/T6.12"),
        )
        assert (line.roadmap_id, line.title, line.state) == ("T6.12", "Work in progress", TicketState.IN_REVIEW)
        assert (line.claim_age_s, line.idle_left_s, line.link.branch) == (0, 0, "feature/T6.12")

    @pytest.mark.parametrize("field", ["claim_age_s", "idle_left_s", "link"])
    def test_none_becomes_the_default(self, field: str) -> None:
        line = ActivityTicketLine.model_validate({**self.REQUIRED, field: None})
        assert line == ActivityTicketLine.model_validate(self.REQUIRED)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("roadmap_id", None, SEActivityTicketLineInvalidRoadmapId),
            ("roadmap_id", "", SEActivityTicketLineInvalidRoadmapId),
            ("roadmap_id", "   ", SEActivityTicketLineInvalidRoadmapId),
            ("roadmap_id", 612, SEActivityTicketLineInvalidRoadmapId),
            ("roadmap_id", "T6", SEActivityTicketLineInvalidRoadmapId),
            ("roadmap_id", "6.12", SEActivityTicketLineInvalidRoadmapId),
            ("roadmap_id", "E6.1", SEActivityTicketLineInvalidRoadmapId),
            ("roadmap_id", "T6.12a", SEActivityTicketLineInvalidRoadmapId),
            ("title", None, SEActivityTicketLineInvalidTitle),
            ("title", "", SEActivityTicketLineInvalidTitle),
            ("title", "   ", SEActivityTicketLineInvalidTitle),
            ("title", 3, SEActivityTicketLineInvalidTitle),
            ("state", None, SEActivityTicketLineInvalidState),
            ("state", "lost", SEActivityTicketLineInvalidState),
            ("state", "RUNNING", SEActivityTicketLineInvalidState),
            ("state", 3, SEActivityTicketLineInvalidState),
            ("claim_age_s", -1, SEActivityTicketLineInvalidClaimAgeS),
            ("claim_age_s", True, SEActivityTicketLineInvalidClaimAgeS),
            ("claim_age_s", 1.5, SEActivityTicketLineInvalidClaimAgeS),
            ("claim_age_s", "3600", SEActivityTicketLineInvalidClaimAgeS),
            ("idle_left_s", -1, SEActivityTicketLineInvalidIdleLeftS),
            ("idle_left_s", False, SEActivityTicketLineInvalidIdleLeftS),
            ("idle_left_s", 1.5, SEActivityTicketLineInvalidIdleLeftS),
            ("idle_left_s", "120", SEActivityTicketLineInvalidIdleLeftS),
            ("link", "feature/T6.12", SEActivityTicketLineInvalidLink),
            ("link", 3, SEActivityTicketLineInvalidLink),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ActivityTicketLine.model_validate({**self.VALID, field: bad})

    @pytest.mark.parametrize(("idle_left_s", "idle"), [(None, False), (0, True), (120, True)])
    def test_a_line_is_idle_exactly_when_it_shows_the_time_left(self, idle_left_s: JsonValue, idle: bool) -> None:
        line = ActivityTicketLine.model_validate({**self.REQUIRED, "idle_left_s": idle_left_s})
        assert line.idle is idle

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ActivityTicketLine.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        line = ActivityTicketLine.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            line.title = "Other"

    def test_round_trip(self) -> None:
        line = ActivityTicketLine.model_validate(self.VALID)
        dumped = line.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"roadmap-id", "title", "state", "claim-age-s", "idle-left-s", "link"}
        assert dumped["link"]["pull-request"] == 212
        assert ActivityTicketLine.model_validate(dumped) == line

    @pytest.mark.parametrize(
        "exception",
        [
            SEActivityTicketLineInvalidClaimAgeS,
            SEActivityTicketLineInvalidIdleLeftS,
            SEActivityTicketLineInvalidLink,
            SEActivityTicketLineInvalidRoadmapId,
            SEActivityTicketLineInvalidState,
            SEActivityTicketLineInvalidTitle,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidActivityTicketLineException)
        assert issubclass(SEInvalidActivityTicketLineException, SEInvalidModelException)
