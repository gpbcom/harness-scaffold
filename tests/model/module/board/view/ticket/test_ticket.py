from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.link.link import BoardLink
from hscaffold.model.module.board.view.ticket.exception import (
    SEBoardTicketLineInvalidAssignee,
    SEBoardTicketLineInvalidBlockedBy,
    SEBoardTicketLineInvalidLink,
    SEBoardTicketLineInvalidRoadmapId,
    SEBoardTicketLineInvalidState,
    SEBoardTicketLineInvalidTitle,
    SEInvalidBoardTicketLineException,
)
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine


class TestBoardTicketLine:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "roadmap_id": "T6.03",
        "title": "Board in the terminal",
        "state": "running",
        "assignee": "ana",
        "blocked_by": ["T6.02"],
        "link": {"worktree": "../p-tickets/T6.03"},
    }

    def test_defaults(self) -> None:
        line = BoardTicketLine(roadmap_id="T6.03", title="Board", state=TicketState.READY)
        assert (line.assignee, line.blocked_by, line.link) == (None, [], BoardLink())
        assert BoardTicketLine.TICKET_ID_PATTERN == r"^T\d+\.\d{2}$"
        assert BoardTicketLine.REQUIRED == {"roadmap_id": "roadmap-id", "title": "title", "state": "state"}

    def test_full_valid_construction(self) -> None:
        line = BoardTicketLine(
            roadmap_id=" T10.03 ",
            title=" Board in the terminal ",
            state=TicketState.IN_REVIEW,
            assignee=" ben ",
            blocked_by=["T6.01", "T6.02"],
            link=BoardLink(branch="feature/x"),
        )
        assert (line.roadmap_id, line.title, line.state) == ("T10.03", "Board in the terminal", TicketState.IN_REVIEW)
        assert (line.assignee, line.blocked_by) == ("ben", ["T6.01", "T6.02"])
        assert line.link == BoardLink(branch="feature/x")

    def test_the_state_and_the_link_are_built_from_their_data(self) -> None:
        line = BoardTicketLine.model_validate(self.VALID)
        assert line.state is TicketState.RUNNING
        assert line.link == BoardLink(worktree="../p-tickets/T6.03")

    @pytest.mark.parametrize("field", ["assignee", "blocked_by", "link"])
    def test_none_becomes_the_default(self, field: str) -> None:
        line = BoardTicketLine.model_validate({**self.VALID, field: None})
        default = BoardTicketLine(roadmap_id="T6.03", title="Board", state=TicketState.READY)
        assert getattr(line, field) == getattr(default, field)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("roadmap_id", None, SEBoardTicketLineInvalidRoadmapId),
            ("roadmap_id", "", SEBoardTicketLineInvalidRoadmapId),
            ("roadmap_id", 3, SEBoardTicketLineInvalidRoadmapId),
            ("roadmap_id", "6.03", SEBoardTicketLineInvalidRoadmapId),
            ("roadmap_id", "T6", SEBoardTicketLineInvalidRoadmapId),
            ("roadmap_id", "T6.3", SEBoardTicketLineInvalidRoadmapId),
            ("roadmap_id", "T6.030", SEBoardTicketLineInvalidRoadmapId),
            ("title", None, SEBoardTicketLineInvalidTitle),
            ("title", "", SEBoardTicketLineInvalidTitle),
            ("title", "   ", SEBoardTicketLineInvalidTitle),
            ("title", 3, SEBoardTicketLineInvalidTitle),
            ("state", None, SEBoardTicketLineInvalidState),
            ("state", "lost", SEBoardTicketLineInvalidState),
            ("state", "RUNNING", SEBoardTicketLineInvalidState),
            ("state", 3, SEBoardTicketLineInvalidState),
            ("assignee", "", SEBoardTicketLineInvalidAssignee),
            ("assignee", 3, SEBoardTicketLineInvalidAssignee),
            ("blocked_by", "T6.02", SEBoardTicketLineInvalidBlockedBy),
            ("blocked_by", [3], SEBoardTicketLineInvalidBlockedBy),
            ("blocked_by", [""], SEBoardTicketLineInvalidBlockedBy),
            ("blocked_by", ["6.02"], SEBoardTicketLineInvalidBlockedBy),
            ("link", 3, SEBoardTicketLineInvalidLink),
            ("link", "found", SEBoardTicketLineInvalidLink),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            BoardTicketLine.model_validate({**self.VALID, field: bad})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("roadmap_id", SEBoardTicketLineInvalidRoadmapId),
            ("title", SEBoardTicketLineInvalidTitle),
            ("state", SEBoardTicketLineInvalidState),
        ],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        values = {key: value for key, value in self.VALID.items() if key != field}
        with pytest.raises(exception):
            BoardTicketLine.model_validate(values)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BoardTicketLine.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        line = BoardTicketLine.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            line.title = "Other"

    def test_round_trip(self) -> None:
        line = BoardTicketLine.model_validate(self.VALID)
        dumped = line.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"roadmap-id", "title", "state", "assignee", "blocked-by", "link"}
        assert set(dumped["link"]) == {"worktree", "branch", "pull-request", "cell", "checks-failed"}
        assert BoardTicketLine.model_validate(dumped) == line
        assert BoardTicketLine.model_validate(line.model_dump()) == line

    @pytest.mark.parametrize(
        "exception",
        [
            SEBoardTicketLineInvalidAssignee,
            SEBoardTicketLineInvalidBlockedBy,
            SEBoardTicketLineInvalidLink,
            SEBoardTicketLineInvalidRoadmapId,
            SEBoardTicketLineInvalidState,
            SEBoardTicketLineInvalidTitle,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidBoardTicketLineException)
        assert issubclass(SEInvalidBoardTicketLineException, SEInvalidModelException)
