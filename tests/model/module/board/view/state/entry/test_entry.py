from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.view.state.entry.entry import StateEntry
from hscaffold.model.module.board.view.state.entry.exception import (
    SEInvalidStateEntryException,
    SEStateEntryInvalidRoadmapId,
    SEStateEntryInvalidState,
)


class TestStateEntry:
    VALID: ClassVar[Dict[str, JsonValue]] = {"roadmap-id": "T6.03", "state": "ready"}

    def test_defaults(self) -> None:
        entry = StateEntry.model_validate(self.VALID)
        assert (entry.roadmap_id, entry.state) == ("T6.03", TicketState.READY)

    def test_full_valid_construction(self) -> None:
        entry = StateEntry(roadmap_id=" T6.03 ", state=TicketState.RUNNING)
        assert entry.roadmap_id == "T6.03"
        assert entry.state is TicketState.RUNNING

    @pytest.mark.parametrize("roadmap_id", ["P6", "E6.1", "T6.03"])
    def test_every_kind_of_roadmap_id_is_accepted(self, roadmap_id: str) -> None:
        assert StateEntry.model_validate({**self.VALID, "roadmap-id": roadmap_id}).roadmap_id == roadmap_id

    @pytest.mark.parametrize("state", list(TicketState))
    def test_a_state_value_is_read_as_its_member(self, state: TicketState) -> None:
        assert StateEntry.model_validate({**self.VALID, "state": state.value}).state is state

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("roadmap-id", SEStateEntryInvalidRoadmapId), ("state", SEStateEntryInvalidState)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            StateEntry.model_validate({**self.VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("roadmap-id", SEStateEntryInvalidRoadmapId), ("state", SEStateEntryInvalidState)],
    )
    def test_a_missing_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        values = {name: value for name, value in self.VALID.items() if name != field}
        with pytest.raises(exception):
            StateEntry.model_validate(values)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("roadmap-id", "", SEStateEntryInvalidRoadmapId),
            ("roadmap-id", "X1", SEStateEntryInvalidRoadmapId),
            ("roadmap-id", "T6.3", SEStateEntryInvalidRoadmapId),
            ("roadmap-id", 3, SEStateEntryInvalidRoadmapId),
            ("state", "", SEStateEntryInvalidState),
            ("state", "nowhere", SEStateEntryInvalidState),
            ("state", "READY", SEStateEntryInvalidState),
            ("state", 3, SEStateEntryInvalidState),
            ("state", True, SEStateEntryInvalidState),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as raised:
            StateEntry.model_validate({**self.VALID, field: bad})
        assert isinstance(raised.value, SEInvalidStateEntryException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            StateEntry.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        entry = StateEntry.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            entry.state = TicketState.DONE

    def test_round_trip(self) -> None:
        entry = StateEntry.model_validate(self.VALID)
        dumped = entry.model_dump(mode="json", by_alias=True)
        assert dumped == {"roadmap-id": "T6.03", "state": "ready"}
        assert StateEntry.model_validate(dumped) == entry
        assert StateEntry.model_validate(entry.model_dump()) == entry
