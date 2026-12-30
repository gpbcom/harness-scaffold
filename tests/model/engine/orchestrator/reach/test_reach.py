from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.reach.exception import (
    SEInvalidTicketReachException,
    SETicketReachInvalidAddress,
    SETicketReachInvalidHint,
    SETicketReachInvalidSkill,
    SETicketReachInvalidTicket,
)
from hscaffold.model.engine.orchestrator.reach.reach import TicketReach


def _required() -> Dict[str, JsonValue]:
    return {"ticket": "T9.30", "skill": "tickets-run"}


def _full() -> Dict[str, JsonValue]:
    return {**_required(), "address": "https://example.org/pull/12", "hint": "claude --from-pr 12"}


class TestTicketReach:
    def test_defaults(self) -> None:
        reach = TicketReach.model_validate(_required())

        assert reach.address is None
        assert reach.hint is None
        for missing in _required():
            data = {key: value for key, value in _required().items() if key != missing}
            with pytest.raises(ValidationError):
                TicketReach.model_validate(data)

    def test_full_valid_construction(self) -> None:
        reach = TicketReach.model_validate(_full())

        assert reach.ticket == "T9.30"
        assert reach.skill == "tickets-run"
        assert reach.address == "https://example.org/pull/12"
        assert reach.hint == "claude --from-pr 12"

    def test_none_becomes_the_default(self) -> None:
        reach = TicketReach.model_validate({**_required(), "address": None, "hint": None})

        assert reach == TicketReach.model_validate(_required())

    def test_the_ticket_is_stripped(self) -> None:
        assert TicketReach(ticket=" T9.30 ", skill="tickets-run").ticket == "T9.30"

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "", SETicketReachInvalidTicket),
            ("ticket", "   ", SETicketReachInvalidTicket),
            ("ticket", 3, SETicketReachInvalidTicket),
            ("ticket", None, SETicketReachInvalidTicket),
            ("skill", "", SETicketReachInvalidSkill),
            ("skill", "tickets_run", SETicketReachInvalidSkill),
            ("skill", "Tickets Run", SETicketReachInvalidSkill),
            ("skill", 3, SETicketReachInvalidSkill),
            ("skill", None, SETicketReachInvalidSkill),
            ("address", "ftp://example.org/x", SETicketReachInvalidAddress),
            ("address", "example.org", SETicketReachInvalidAddress),
            ("address", "", SETicketReachInvalidAddress),
            ("address", 3, SETicketReachInvalidAddress),
            ("hint", "   ", SETicketReachInvalidHint),
            ("hint", 3, SETicketReachInvalidHint),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            TicketReach.model_validate({**_full(), field: value})

        assert isinstance(raised.value, SEInvalidTicketReachException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            TicketReach.model_validate({**_required(), "colour": "red"})

    def test_round_trip(self) -> None:
        reach = TicketReach.model_validate(_full())

        assert TicketReach.model_validate(reach.model_dump()) == reach
        assert TicketReach.model_validate_json(reach.model_dump_json()) == reach

    def test_the_model_is_frozen(self) -> None:
        reach = TicketReach.model_validate(_required())

        with pytest.raises(ValidationError):
            reach.skill = "tickets-approve"
