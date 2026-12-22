from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.efficiency.phase.exception import (
    SEInvalidPhaseFactsException,
    SEPhaseFactsDuplicateTicket,
    SEPhaseFactsInvalidHostAvailable,
    SEPhaseFactsInvalidPhase,
    SEPhaseFactsInvalidTickets,
)
from hscaffold.model.module.rule.efficiency.phase.phase import PhaseFacts
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts


class TestPhaseFacts:
    def test_defaults(self) -> None:
        facts = PhaseFacts.model_validate({"phase": "P5", "tickets": []})

        assert facts.phase == "P5"
        assert facts.tickets == []
        assert facts.host_available is False

    def test_full_valid_construction(self) -> None:
        facts = PhaseFacts.model_validate(
            {
                "phase": " P5 ",
                "tickets": [
                    {"ticket": "T5.11", "done": True},
                    TicketFacts.model_validate({"ticket": "T5.12", "done": False}),
                ],
                "host-available": True,
            }
        )

        assert facts.phase == "P5"
        assert [ticket.ticket for ticket in facts.tickets] == ["T5.11", "T5.12"]
        assert all(isinstance(ticket, TicketFacts) for ticket in facts.tickets)
        assert facts.host_available is True

    def test_none_becomes_the_default(self) -> None:
        facts = PhaseFacts.model_validate({"phase": "P5", "tickets": [], "host-available": None})

        assert facts.host_available is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("phase", "5", SEPhaseFactsInvalidPhase),
            ("phase", "P", SEPhaseFactsInvalidPhase),
            ("phase", "P5.1", SEPhaseFactsInvalidPhase),
            ("phase", "T5.12", SEPhaseFactsInvalidPhase),
            ("phase", "", SEPhaseFactsInvalidPhase),
            ("phase", 5, SEPhaseFactsInvalidPhase),
            ("phase", None, SEPhaseFactsInvalidPhase),
            ("tickets", "T5.12", SEPhaseFactsInvalidTickets),
            ("tickets", 5, SEPhaseFactsInvalidTickets),
            ("tickets", [5], SEPhaseFactsInvalidTickets),
            ("tickets", ["T5.12"], SEPhaseFactsInvalidTickets),
            ("host-available", "yes", SEPhaseFactsInvalidHostAvailable),
            ("host-available", 1, SEPhaseFactsInvalidHostAvailable),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"phase": "P5", "tickets": []}
        data[field] = value

        with pytest.raises(exception):
            PhaseFacts.model_validate(data)

    def test_a_duplicate_ticket_is_refused(self) -> None:
        tickets: List[JsonValue] = [
            {"ticket": "T5.12", "done": True},
            {"ticket": "T5.12", "done": False},
        ]

        with pytest.raises(SEPhaseFactsDuplicateTicket):
            PhaseFacts.model_validate({"phase": "P5", "tickets": tickets})

    @pytest.mark.parametrize(
        "exception",
        [
            SEPhaseFactsDuplicateTicket,
            SEPhaseFactsInvalidHostAvailable,
            SEPhaseFactsInvalidPhase,
            SEPhaseFactsInvalidTickets,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPhaseFactsException)
        assert issubclass(SEInvalidPhaseFactsException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PhaseFacts.model_validate({"phase": "P5", "tickets": [], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        facts = PhaseFacts.model_validate({"phase": "P5", "tickets": []})

        with pytest.raises(ValidationError):
            facts.phase = "P6"

    def test_round_trip(self) -> None:
        facts = PhaseFacts.model_validate(
            {
                "phase": "P5",
                "tickets": [{"ticket": "T5.12", "done": True, "calls": 2}],
                "host-available": True,
            }
        )

        assert "host-available" in facts.model_dump()
        assert PhaseFacts.model_validate(facts.model_dump()) == facts
        assert PhaseFacts.model_validate_json(facts.model_dump_json()) == facts
