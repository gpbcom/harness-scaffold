from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.column.mapping.exception import (
    SEColumnMappingInvalidBacklog,
    SEColumnMappingInvalidDone,
    SEColumnMappingInvalidInReview,
    SEColumnMappingInvalidPlanned,
    SEColumnMappingInvalidReady,
    SEColumnMappingInvalidRunning,
    SEInvalidColumnMappingException,
)
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import TicketState

VALID = {
    "backlog": "Backlog",
    "ready": "Ready",
    "planned": "Planned",
    "running": "Running",
    "in-review": "In review",
    "done": "Done",
}


class TestColumnMapping:
    def test_defaults(self) -> None:
        assert ColumnMapping.STATES == (
            TicketState.BACKLOG,
            TicketState.READY,
            TicketState.PLANNED,
            TicketState.RUNNING,
            TicketState.IN_REVIEW,
            TicketState.DONE,
        )
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises((SEInvalidColumnMappingException, ValidationError)):
                ColumnMapping.model_validate(data)

    def test_full_valid_construction(self) -> None:
        by_key = ColumnMapping.model_validate({**VALID, "backlog": " Backlog "})
        by_name = ColumnMapping(
            backlog="Backlog",
            ready="Ready",
            planned="Planned",
            running="Running",
            in_review="In review",
            done="Done",
        )
        assert by_key == by_name
        assert by_key.in_review == "In review"

    def test_none_becomes_the_default(self) -> None:
        for field in VALID:
            with pytest.raises(SEInvalidColumnMappingException):
                ColumnMapping.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("backlog", SEColumnMappingInvalidBacklog),
            ("ready", SEColumnMappingInvalidReady),
            ("planned", SEColumnMappingInvalidPlanned),
            ("running", SEColumnMappingInvalidRunning),
            ("in-review", SEColumnMappingInvalidInReview),
            ("done", SEColumnMappingInvalidDone),
        ],
    )
    @pytest.mark.parametrize("value", ["", "   ", 3, ["x"]])
    def test_rejects_bad_values(self, field: str, exception: type, value: JsonValue) -> None:
        with pytest.raises(exception) as raised:
            ColumnMapping.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidColumnMappingException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidColumnMappingException, ValidationError)):
            ColumnMapping.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        mapping = ColumnMapping.model_validate(VALID)
        assert mapping.model_dump() == VALID
        assert ColumnMapping.model_validate(mapping.model_dump()) == mapping
        assert ColumnMapping.model_validate_json(mapping.model_dump_json()) == mapping

    @pytest.mark.parametrize("state", list(TicketState))
    def test_column_for_returns_the_column_of_every_state(self, state: TicketState) -> None:
        mapping = ColumnMapping.model_validate(VALID)
        assert mapping.column_for(state) == VALID[state.value]

    @pytest.mark.parametrize("state", list(TicketState))
    def test_state_of_returns_the_state_of_a_known_column(self, state: TicketState) -> None:
        mapping = ColumnMapping.model_validate(VALID)
        assert mapping.state_of(VALID[state.value]) is state

    def test_state_of_returns_none_for_an_unknown_column(self) -> None:
        assert ColumnMapping.model_validate(VALID).state_of("Nowhere") is None

    def test_state_of_returns_the_first_state_when_columns_repeat(self) -> None:
        mapping = ColumnMapping.model_validate({**VALID, "ready": "Backlog"})
        assert mapping.state_of("Backlog") is TicketState.BACKLOG

    def test_the_model_is_frozen(self) -> None:
        mapping = ColumnMapping.model_validate(VALID)
        with pytest.raises(ValidationError):
            mapping.done = "x"
