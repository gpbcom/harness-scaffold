from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.state.entry.entry import StateEntry
from hscaffold.model.module.board.view.state.exception import (
    SEBoardStatesDuplicateTicket,
    SEBoardStatesInvalidEntries,
    SEInvalidBoardStatesException,
)
from hscaffold.model.module.board.view.state.state import BoardStates


class TestBoardStates:
    VALID: ClassVar[Dict[str, JsonValue]] = {
        "entries": [{"roadmap-id": "T6.03", "state": "running"}, {"roadmap-id": "T6.01", "state": "done"}]
    }

    def test_defaults(self) -> None:
        states = BoardStates()
        assert states.entries == []
        assert states.ticket_ids() == []

    def test_full_valid_construction(self) -> None:
        entry = StateEntry(roadmap_id="T6.03", state=TicketState.RUNNING)
        assert BoardStates(entries=[entry]).entries == [entry]

    def test_none_becomes_the_default(self) -> None:
        assert BoardStates.model_validate({"entries": None}) == BoardStates()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("entries", "", SEBoardStatesInvalidEntries),
            ("entries", "T6.03", SEBoardStatesInvalidEntries),
            ("entries", 3, SEBoardStatesInvalidEntries),
            ("entries", {}, SEBoardStatesInvalidEntries),
            ("entries", ["T6.03"], SEBoardStatesInvalidEntries),
            ("entries", [None], SEBoardStatesInvalidEntries),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as raised:
            BoardStates.model_validate({field: bad})
        assert isinstance(raised.value, SEInvalidBoardStatesException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize("second_state", ["running", "done"])
    def test_two_entries_of_one_ticket_are_refused(self, second_state: str) -> None:
        entries = [{"roadmap-id": "T6.03", "state": "running"}, {"roadmap-id": " T6.03 ", "state": second_state}]
        with pytest.raises(SEBoardStatesDuplicateTicket) as raised:
            BoardStates.model_validate({"entries": entries})
        assert isinstance(raised.value, SEInvalidBoardStatesException)

    @pytest.mark.parametrize(
        ("roadmap_id", "state"),
        [("T6.03", TicketState.RUNNING), ("T6.01", TicketState.DONE), ("T6.02", None)],
    )
    def test_the_state_of_a_ticket_is_that_of_its_entry_or_none(
        self, roadmap_id: str, state: Optional[TicketState]
    ) -> None:
        assert BoardStates.model_validate(self.VALID).state_of(roadmap_id) is state

    def test_the_ticket_ids_keep_the_order_of_the_entries(self) -> None:
        assert BoardStates.model_validate(self.VALID).ticket_ids() == ["T6.03", "T6.01"]

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BoardStates.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        states = BoardStates()
        with pytest.raises(ValidationError):
            states.entries = []

    def test_round_trip(self) -> None:
        states = BoardStates.model_validate(self.VALID)
        dumped = states.model_dump(mode="json", by_alias=True)
        assert dumped == self.VALID
        assert BoardStates.model_validate(dumped) == states
        assert BoardStates.model_validate(states.model_dump()) == states
