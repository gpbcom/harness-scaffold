from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.plan.holding.exception import (
    SEInvalidTicketHoldingException,
    SETicketHoldingInvalidFiles,
    SETicketHoldingInvalidTicket,
)
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding


def valid_data() -> Dict[str, JsonValue]:
    return {"ticket": "T1.02", "files": ["src/a.py"]}


class TestTicketHolding:
    def test_defaults(self) -> None:
        holding = TicketHolding.model_validate({"ticket": "T1.02"})

        assert holding.files == []
        assert TicketHolding.model_fields["ticket"].is_required()

    def test_full_valid_construction(self) -> None:
        holding = TicketHolding(ticket=" spike-folder ", files=["src/a.py", "docs/b.md"])

        assert holding.ticket == "spike-folder"
        assert holding.files == ["src/a.py", "docs/b.md"]

    def test_none_becomes_the_default(self) -> None:
        assert TicketHolding.model_validate({"ticket": "T1.02", "files": None}).files == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SETicketHoldingInvalidTicket),
            ("ticket", "  ", SETicketHoldingInvalidTicket),
            ("ticket", None, SETicketHoldingInvalidTicket),
            ("ticket", 5, SETicketHoldingInvalidTicket),
            ("files", "src/a.py", SETicketHoldingInvalidFiles),
            ("files", 5, SETicketHoldingInvalidFiles),
            ("files", [""], SETicketHoldingInvalidFiles),
            ("files", ["  "], SETicketHoldingInvalidFiles),
            ("files", [5], SETicketHoldingInvalidFiles),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            TicketHolding.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        data = valid_data()
        data["colour"] = "red"

        with pytest.raises(ValidationError):
            TicketHolding.model_validate(data)

    def test_round_trip(self) -> None:
        holding = TicketHolding.model_validate(valid_data())

        assert TicketHolding.model_validate(holding.model_dump()) == holding
        assert TicketHolding.model_validate_json(holding.model_dump_json()) == holding

    @pytest.mark.parametrize("exception", [SETicketHoldingInvalidFiles, SETicketHoldingInvalidTicket])
    def test_every_field_exception_is_an_invalid_ticket_holding_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidTicketHoldingException)
        assert issubclass(SEInvalidTicketHoldingException, SEInvalidModelException)

    def test_the_model_is_frozen(self) -> None:
        holding = TicketHolding.model_validate(valid_data())

        with pytest.raises(ValidationError):
            holding.ticket = "other"
