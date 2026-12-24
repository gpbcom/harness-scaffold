from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.rule.status.count.count import TicketStateCount
from hscaffold.model.module.rule.status.count.exception import (
    SEInvalidTicketStateCountException,
    SETicketStateCountInvalidCount,
    SETicketStateCountInvalidState,
)


class TestTicketStateCount:
    DATA: ClassVar[Dict[str, JsonValue]] = {"state": "ready", "count": 2}

    def test_defaults(self) -> None:
        count = TicketStateCount(state=TicketState.READY, count=0)

        assert count.count == 0
        assert TicketStateCount.COUNT_MIN == 0

    @pytest.mark.parametrize("state", list(TicketState))
    def test_full_valid_construction(self, state: TicketState) -> None:
        by_member = TicketStateCount(state=state, count=7)
        by_value = TicketStateCount.model_validate({"state": state.value, "count": 7})

        assert by_member.state is state
        assert by_value.state is state
        assert by_value.count == 7

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("state", SETicketStateCountInvalidState), ("count", SETicketStateCountInvalidCount)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            TicketStateCount.model_validate({**self.DATA, field: None})

    @pytest.mark.parametrize("field", ["state", "count"])
    def test_a_missing_required_field_is_refused(self, field: str) -> None:
        data = dict(self.DATA)
        del data[field]

        with pytest.raises(ValidationError):
            TicketStateCount.model_validate(data)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("state", "archived", SETicketStateCountInvalidState),
            ("state", "Ready", SETicketStateCountInvalidState),
            ("state", " ready ", SETicketStateCountInvalidState),
            ("state", "in_review", SETicketStateCountInvalidState),
            ("state", "", SETicketStateCountInvalidState),
            ("state", 1, SETicketStateCountInvalidState),
            ("state", ["ready"], SETicketStateCountInvalidState),
            ("count", -1, SETicketStateCountInvalidCount),
            ("count", True, SETicketStateCountInvalidCount),
            ("count", False, SETicketStateCountInvalidCount),
            ("count", 1.5, SETicketStateCountInvalidCount),
            ("count", "1", SETicketStateCountInvalidCount),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            TicketStateCount.model_validate({**self.DATA, field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TicketStateCount.model_validate({**self.DATA, "colour": "red"})

    def test_a_field_cannot_be_assigned_after_construction(self) -> None:
        count = TicketStateCount.model_validate(self.DATA)

        with pytest.raises(ValidationError):
            count.count = 3

    @pytest.mark.parametrize("exception", [SETicketStateCountInvalidCount, SETicketStateCountInvalidState])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTicketStateCountException)
        assert issubclass(SEInvalidTicketStateCountException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        count = TicketStateCount(state=TicketState.IN_REVIEW, count=3)

        assert TicketStateCount.model_validate(count.model_dump()) == count
        assert TicketStateCount.model_validate_json(count.model_dump_json()) == count
