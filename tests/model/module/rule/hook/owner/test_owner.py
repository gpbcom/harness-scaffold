from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.module.rule.hook.owner.exception import (
    SEFailureOwnersInvalidOpenTickets,
    SEFailureOwnersInvalidOtherFiles,
    SEFailureOwnersInvalidOwn,
)
from hscaffold.model.module.rule.hook.owner.owner import FailureOwners
from hscaffold.model.module.ticket.plan.holding.holding import TicketHolding


class TestFailureOwners:
    def test_defaults(self) -> None:
        owners = FailureOwners()

        assert owners.own == []
        assert owners.other_files == []
        assert owners.open_tickets == []

    def test_full_valid_construction(self) -> None:
        owners = FailureOwners.model_validate(
            {
                "own": [" src/a.py ", "tests/test_a.py"],
                "other_files": ["  src/b.py  "],
                "open_tickets": [
                    TicketHolding(ticket="T9.1", files=["src/c.py"]),
                    {"ticket": "T9.2", "files": ["src/d.py"]},
                ],
            }
        )

        assert owners.own == ["src/a.py", "tests/test_a.py"]
        assert owners.other_files == ["src/b.py"]
        assert owners.open_tickets == [
            TicketHolding(ticket="T9.1", files=["src/c.py"]),
            TicketHolding(ticket="T9.2", files=["src/d.py"]),
        ]

    @pytest.mark.parametrize("field", ["own", "other_files", "open_tickets"])
    def test_none_becomes_the_default(self, field: str) -> None:
        owners = FailureOwners.model_validate({field: None})

        assert owners == FailureOwners()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("own", [""], SEFailureOwnersInvalidOwn),
            ("own", ["   "], SEFailureOwnersInvalidOwn),
            ("own", ["src/a.py", ""], SEFailureOwnersInvalidOwn),
            ("own", [5], SEFailureOwnersInvalidOwn),
            ("own", [True], SEFailureOwnersInvalidOwn),
            ("own", "src/a.py", SEFailureOwnersInvalidOwn),
            ("own", {"src/a.py": "src/b.py"}, SEFailureOwnersInvalidOwn),
            ("own", 5, SEFailureOwnersInvalidOwn),
            ("own", True, SEFailureOwnersInvalidOwn),
            ("other_files", [""], SEFailureOwnersInvalidOtherFiles),
            ("other_files", ["   "], SEFailureOwnersInvalidOtherFiles),
            ("other_files", ["src/a.py", ""], SEFailureOwnersInvalidOtherFiles),
            ("other_files", [5], SEFailureOwnersInvalidOtherFiles),
            ("other_files", [True], SEFailureOwnersInvalidOtherFiles),
            ("other_files", "src/a.py", SEFailureOwnersInvalidOtherFiles),
            ("other_files", {"src/a.py": "src/b.py"}, SEFailureOwnersInvalidOtherFiles),
            ("other_files", 5, SEFailureOwnersInvalidOtherFiles),
            ("other_files", True, SEFailureOwnersInvalidOtherFiles),
            ("open_tickets", "T9.1", SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", {"ticket": "T9.1"}, SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", 5, SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", True, SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", ["T9.1"], SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", [5], SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", [True], SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", [None], SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", [{"files": ["src/a.py"]}], SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", [{"ticket": ""}], SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", [{"ticket": "T9.1", "files": "src/a.py"}], SEFailureOwnersInvalidOpenTickets),
            ("open_tickets", [{"ticket": "T9.1", "colour": "red"}], SEFailureOwnersInvalidOpenTickets),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {field: value}

        with pytest.raises(exception):
            FailureOwners.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FailureOwners.model_validate({"colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        owners = FailureOwners()

        with pytest.raises(ValidationError):
            owners.own = ["src/a.py"]

    def test_round_trip(self) -> None:
        owners = FailureOwners(
            own=["src/a.py"],
            other_files=["src/b.py"],
            open_tickets=[TicketHolding(ticket="T9.1", files=["src/c.py"])],
        )

        assert FailureOwners.model_validate(owners.model_dump()) == owners
        assert FailureOwners.model_validate_json(owners.model_dump_json()) == owners
