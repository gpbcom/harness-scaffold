from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.model.module.rule.efficiency.epic.exception import (
    SEEpicFactsDuplicateTicket,
    SEEpicFactsInvalidEpic,
    SEEpicFactsInvalidHostAvailable,
    SEEpicFactsInvalidTickets,
    SEInvalidEpicFactsException,
)
from hscaffold.model.module.rule.efficiency.ticket.ticket import TicketFacts


class TestEpicFacts:
    def test_defaults(self) -> None:
        facts = EpicFacts.model_validate({"epic": "E6.1", "tickets": []})

        assert facts.epic == "E6.1"
        assert facts.tickets == []
        assert facts.host_available is False

    def test_full_valid_construction(self) -> None:
        facts = EpicFacts.model_validate(
            {
                "epic": " E6.1 ",
                "tickets": [
                    {"ticket": "T6.11", "done": True},
                    TicketFacts.model_validate({"ticket": "T6.12", "done": False}),
                ],
                "host-available": True,
            }
        )

        assert facts.epic == "E6.1"
        assert [ticket.ticket for ticket in facts.tickets] == ["T6.11", "T6.12"]
        assert all(isinstance(ticket, TicketFacts) for ticket in facts.tickets)
        assert facts.host_available is True

    def test_an_epic_is_stripped(self) -> None:
        facts = EpicFacts.model_validate({"epic": " E6.1 ", "tickets": []})

        assert facts.epic == "E6.1"

    def test_none_becomes_the_default(self) -> None:
        facts = EpicFacts.model_validate({"epic": "E6.1", "tickets": [], "host-available": None})

        assert facts.host_available is False

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("epic", "P6", SEEpicFactsInvalidEpic),
            ("epic", "E6", SEEpicFactsInvalidEpic),
            ("epic", "6.1", SEEpicFactsInvalidEpic),
            ("epic", "", SEEpicFactsInvalidEpic),
            ("epic", 3, SEEpicFactsInvalidEpic),
            ("epic", None, SEEpicFactsInvalidEpic),
            ("tickets", "T6.12", SEEpicFactsInvalidTickets),
            ("tickets", 5, SEEpicFactsInvalidTickets),
            ("tickets", [5], SEEpicFactsInvalidTickets),
            ("tickets", ["T6.12"], SEEpicFactsInvalidTickets),
            ("host-available", "yes", SEEpicFactsInvalidHostAvailable),
            ("host-available", 1, SEEpicFactsInvalidHostAvailable),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"epic": "E6.1", "tickets": []}
        data[field] = value

        with pytest.raises(exception):
            EpicFacts.model_validate(data)

    def test_a_duplicate_ticket_is_refused(self) -> None:
        tickets: List[JsonValue] = [
            {"ticket": "T6.12", "done": True},
            {"ticket": "T6.12", "done": False},
        ]

        with pytest.raises(SEEpicFactsDuplicateTicket):
            EpicFacts.model_validate({"epic": "E6.1", "tickets": tickets})

    @pytest.mark.parametrize(
        "exception",
        [
            SEEpicFactsDuplicateTicket,
            SEEpicFactsInvalidEpic,
            SEEpicFactsInvalidHostAvailable,
            SEEpicFactsInvalidTickets,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEpicFactsException)
        assert issubclass(SEInvalidEpicFactsException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            EpicFacts.model_validate({"epic": "E6.1", "tickets": [], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        facts = EpicFacts.model_validate({"epic": "E6.1", "tickets": []})

        with pytest.raises(ValidationError):
            facts.epic = "E6.2"

    def test_round_trip(self) -> None:
        facts = EpicFacts.model_validate(
            {
                "epic": "E6.1",
                "tickets": [{"ticket": "T6.12", "done": True, "calls": 2}],
                "host-available": True,
            }
        )

        assert "host-available" in facts.model_dump()
        assert EpicFacts.model_validate(facts.model_dump()) == facts
        assert EpicFacts.model_validate_json(facts.model_dump_json()) == facts

    def test_the_json_has_kebab_case_keys_and_is_stable(self) -> None:
        data: Dict[str, JsonValue] = {
            "epic": "E6.1",
            "tickets": [{"ticket": "T6.12", "done": True}],
            "host-available": True,
        }

        first = EpicFacts.model_validate(data).model_dump_json()
        second = EpicFacts.model_validate(data).model_dump_json()

        assert '"host-available"' in first
        assert "host_available" not in first
        assert first == second
