from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.node.exception import (
    SEGraphTicketInvalidArea,
    SEGraphTicketInvalidDeps,
    SEGraphTicketInvalidExternal,
    SEGraphTicketInvalidField,
    SEGraphTicketInvalidId,
    SEGraphTicketInvalidSize,
    SEGraphTicketInvalidSprint,
    SEInvalidGraphTicketException,
)
from hscaffold.model.module.ticket.schedule.node.node import GraphTicket
from hscaffold.model.module.ticket.schedule.wait.exception import SEFieldWaitEndBeforeStart
from hscaffold.model.module.ticket.schedule.wait.wait import FieldWait


class TestGraphTicket:
    @staticmethod
    def _wait() -> Dict[str, JsonValue]:
        return {"after": "A pilot signs.", "start": "2027-01-04", "end": "2027-01-18"}

    def test_defaults(self) -> None:
        ticket = GraphTicket.model_validate({"id": "T0.03", "size": "M"})

        assert ticket.deps == []
        assert ticket.external == []
        assert ticket.area == ""
        assert ticket.sprint is None
        assert ticket.field is None
        for name in ("id", "size"):
            assert GraphTicket.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        ticket = GraphTicket.model_validate(
            {
                "id": " T0.03 ",
                "deps": [" T0.01 ", "T0.02"],
                "external": [" A pilot signs. "],
                "area": " src/hscaffold/core/ ",
                "size": " L ",
                "sprint": " S01 ",
                "field": self._wait(),
            }
        )

        assert ticket.id == "T0.03"
        assert ticket.deps == ["T0.01", "T0.02"]
        assert ticket.external == ["A pilot signs."]
        assert ticket.area == "src/hscaffold/core/"
        assert ticket.size == "L"
        assert ticket.sprint == "S01"
        assert ticket.field == FieldWait.model_validate(self._wait())

    @pytest.mark.parametrize(
        ("field", "default"),
        [("deps", []), ("external", []), ("area", ""), ("sprint", None), ("field", None)],
    )
    def test_none_becomes_the_default(self, field: str, default: JsonValue) -> None:
        ticket = GraphTicket.model_validate({"id": "T0.03", "size": "M", field: None})

        assert getattr(ticket, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEGraphTicketInvalidId),
            ("id", "  ", SEGraphTicketInvalidId),
            ("id", "T0.1", SEGraphTicketInvalidId),
            ("id", "K01", SEGraphTicketInvalidId),
            ("id", 5, SEGraphTicketInvalidId),
            ("id", None, SEGraphTicketInvalidId),
            ("deps", "T0.01", SEGraphTicketInvalidDeps),
            ("deps", [""], SEGraphTicketInvalidDeps),
            ("deps", ["T0.1"], SEGraphTicketInvalidDeps),
            ("deps", ["K01"], SEGraphTicketInvalidDeps),
            ("deps", [5], SEGraphTicketInvalidDeps),
            ("deps", ["T0.01", "T0.01"], SEGraphTicketInvalidDeps),
            ("external", "a pilot", SEGraphTicketInvalidExternal),
            ("external", [""], SEGraphTicketInvalidExternal),
            ("external", ["  "], SEGraphTicketInvalidExternal),
            ("external", [5], SEGraphTicketInvalidExternal),
            ("area", 5, SEGraphTicketInvalidArea),
            ("area", ["src/"], SEGraphTicketInvalidArea),
            ("size", "", SEGraphTicketInvalidSize),
            ("size", "  ", SEGraphTicketInvalidSize),
            ("size", 5, SEGraphTicketInvalidSize),
            ("size", None, SEGraphTicketInvalidSize),
            ("sprint", "", SEGraphTicketInvalidSprint),
            ("sprint", "  ", SEGraphTicketInvalidSprint),
            ("sprint", 5, SEGraphTicketInvalidSprint),
            ("field", 5, SEGraphTicketInvalidField),
            ("field", "later", SEGraphTicketInvalidField),
            ("field", [], SEGraphTicketInvalidField),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            GraphTicket.model_validate({"id": "T0.03", "size": "M", field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GraphTicket.model_validate({"id": "T0.03", "size": "M", "colour": "red"})

    def test_round_trip(self) -> None:
        ticket = GraphTicket.model_validate({"id": "T0.03", "size": "M", "deps": ["T0.01"], "field": self._wait()})

        assert GraphTicket.model_validate(ticket.model_dump(by_alias=True)) == ticket
        assert GraphTicket.model_validate_json(ticket.model_dump_json(by_alias=True)) == ticket

    def test_an_empty_area_is_accepted(self) -> None:
        assert GraphTicket.model_validate({"id": "T0.03", "size": "M", "area": "  "}).area == ""

    def test_a_field_wait_that_ends_before_it_starts_is_refused_with_its_own_exception(self) -> None:
        with pytest.raises(SEFieldWaitEndBeforeStart):
            GraphTicket.model_validate({"id": "T0.03", "size": "M", "field": {**self._wait(), "end": "2027-01-01"}})

    def test_the_model_is_frozen(self) -> None:
        ticket = GraphTicket.model_validate({"id": "T0.03", "size": "M"})

        with pytest.raises(ValidationError):
            ticket.size = "S"

    @pytest.mark.parametrize(
        "exception",
        [
            SEGraphTicketInvalidArea,
            SEGraphTicketInvalidDeps,
            SEGraphTicketInvalidExternal,
            SEGraphTicketInvalidField,
            SEGraphTicketInvalidId,
            SEGraphTicketInvalidSize,
            SEGraphTicketInvalidSprint,
        ],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidGraphTicketException)
        assert issubclass(SEInvalidGraphTicketException, SEInvalidModelException)
