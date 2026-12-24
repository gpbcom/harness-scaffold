from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.phase.exception import (
    SEBoardPhaseBlockDuplicateTicket,
    SEBoardPhaseBlockInvalidRoadmapId,
    SEBoardPhaseBlockInvalidTickets,
    SEBoardPhaseBlockInvalidTitle,
    SEInvalidBoardPhaseBlockException,
)
from hscaffold.model.module.board.view.phase.phase import BoardPhaseBlock
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine


class TestBoardPhaseBlock:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "roadmap_id": "P6",
        "title": "Board, GitFlow and release",
        "tickets": [{"roadmap_id": "T6.01", "title": "Board", "state": "done"}],
    }

    @staticmethod
    def _a_line(roadmap_id: str, state: TicketState) -> BoardTicketLine:
        return BoardTicketLine(roadmap_id=roadmap_id, title="A ticket", state=state)

    def _a_block(self) -> BoardPhaseBlock:
        lines: List[BoardTicketLine] = [
            self._a_line("T6.01", TicketState.BACKLOG),
            self._a_line("T6.02", TicketState.DONE),
            self._a_line("T6.03", TicketState.READY),
            self._a_line("T6.04", TicketState.DONE),
            self._a_line("T6.05", TicketState.RUNNING),
        ]
        return BoardPhaseBlock(roadmap_id="P6", title="Board", tickets=lines)

    def test_defaults(self) -> None:
        block = BoardPhaseBlock(roadmap_id="P6", title="Board")
        assert (block.tickets, block.done_count, block.ticket_count, block.columns()) == ([], 0, 0, [])
        assert BoardPhaseBlock.PHASE_ID_PATTERN == r"^P\d+$"
        assert BoardPhaseBlock.REQUIRED == {"roadmap_id": "roadmap-id", "title": "title"}

    def test_full_valid_construction(self) -> None:
        line = self._a_line("T10.01", TicketState.DONE)
        block = BoardPhaseBlock(roadmap_id=" P10 ", title=" Release ", tickets=[line])
        assert (block.roadmap_id, block.title, block.tickets) == ("P10", "Release", [line])

    def test_a_line_is_built_from_its_mapping(self) -> None:
        block = BoardPhaseBlock.model_validate(self.VALID)
        assert block.tickets == [BoardTicketLine(roadmap_id="T6.01", title="Board", state=TicketState.DONE)]

    def test_the_columns_are_ordered_from_done_to_backlog(self) -> None:
        assert BoardPhaseBlock.COLUMN_ORDER == [
            TicketState.DONE,
            TicketState.RUNNING,
            TicketState.IN_REVIEW,
            TicketState.PLANNED,
            TicketState.READY,
            TicketState.BACKLOG,
        ]

    def test_the_lines_of_a_state_keep_their_order(self) -> None:
        done = self._a_block().in_state(TicketState.DONE)
        assert [line.roadmap_id for line in done] == ["T6.02", "T6.04"]

    def test_a_state_without_a_line_gives_no_line(self) -> None:
        assert self._a_block().in_state(TicketState.PLANNED) == []

    def test_an_empty_column_is_left_out(self) -> None:
        assert self._a_block().columns() == [
            TicketState.DONE,
            TicketState.RUNNING,
            TicketState.READY,
            TicketState.BACKLOG,
        ]

    def test_the_done_lines_and_every_line_are_counted(self) -> None:
        block = self._a_block()
        assert (block.done_count, block.ticket_count) == (2, 5)

    def test_two_lines_of_one_ticket_are_refused(self) -> None:
        lines = [self._a_line("T6.01", TicketState.DONE), self._a_line("T6.01", TicketState.READY)]
        with pytest.raises(SEBoardPhaseBlockDuplicateTicket):
            BoardPhaseBlock(roadmap_id="P6", title="Board", tickets=lines)

    def test_none_becomes_the_default(self) -> None:
        assert BoardPhaseBlock.model_validate({**self.VALID, "tickets": None}).tickets == []

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("roadmap_id", None, SEBoardPhaseBlockInvalidRoadmapId),
            ("roadmap_id", "", SEBoardPhaseBlockInvalidRoadmapId),
            ("roadmap_id", 3, SEBoardPhaseBlockInvalidRoadmapId),
            ("roadmap_id", "6", SEBoardPhaseBlockInvalidRoadmapId),
            ("roadmap_id", "p6", SEBoardPhaseBlockInvalidRoadmapId),
            ("roadmap_id", "P6.1", SEBoardPhaseBlockInvalidRoadmapId),
            ("title", None, SEBoardPhaseBlockInvalidTitle),
            ("title", "", SEBoardPhaseBlockInvalidTitle),
            ("title", "   ", SEBoardPhaseBlockInvalidTitle),
            ("title", 3, SEBoardPhaseBlockInvalidTitle),
            ("tickets", 3, SEBoardPhaseBlockInvalidTickets),
            ("tickets", "T6.01", SEBoardPhaseBlockInvalidTickets),
            ("tickets", [3], SEBoardPhaseBlockInvalidTickets),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            BoardPhaseBlock.model_validate({**self.VALID, field: bad})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("roadmap_id", SEBoardPhaseBlockInvalidRoadmapId), ("title", SEBoardPhaseBlockInvalidTitle)],
    )
    def test_a_missing_required_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        values = {key: value for key, value in self.VALID.items() if key != field}
        with pytest.raises(exception):
            BoardPhaseBlock.model_validate(values)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BoardPhaseBlock.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        block = BoardPhaseBlock.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            block.title = "Other"

    def test_round_trip(self) -> None:
        block = BoardPhaseBlock.model_validate(self.VALID)
        dumped = block.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"roadmap-id", "title", "tickets"}
        assert dumped["tickets"][0]["roadmap-id"] == "T6.01"
        assert BoardPhaseBlock.model_validate(dumped) == block
        assert BoardPhaseBlock.model_validate(block.model_dump()) == block

    @pytest.mark.parametrize(
        "exception",
        [
            SEBoardPhaseBlockDuplicateTicket,
            SEBoardPhaseBlockInvalidRoadmapId,
            SEBoardPhaseBlockInvalidTickets,
            SEBoardPhaseBlockInvalidTitle,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidBoardPhaseBlockException)
        assert issubclass(SEInvalidBoardPhaseBlockException, SEInvalidModelException)
