from __future__ import annotations

# Standard library imports
from datetime import date
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.merge.exception import (
    SEInvalidMergedTicketsException,
    SEMergedTicketsInvalidAsOf,
    SEMergedTicketsInvalidTickets,
)
from hscaffold.model.module.ticket.schedule.merge.merge import MergedTickets


def valid_data() -> Dict[str, JsonValue]:
    return {"tickets": ["T1.01", "T1.02"], "as_of": "2026-12-29"}


class TestMergedTickets:
    def test_defaults(self) -> None:
        merged = MergedTickets.model_validate({"as_of": "2026-12-29"})

        assert merged.tickets == []
        assert MergedTickets.model_fields["as_of"].is_required()

    def test_full_valid_construction(self) -> None:
        merged = MergedTickets(tickets=[" T1.01 ", "T2.03"], as_of=date(2026, 12, 29))

        assert merged.tickets == ["T1.01", "T2.03"]
        assert merged.as_of == date(2026, 12, 29)

    def test_an_iso_string_is_read_as_a_date(self) -> None:
        assert MergedTickets.model_validate(valid_data()).as_of == date(2026, 12, 29)

    def test_the_tickets_are_kept_sorted_by_phase_then_number(self) -> None:
        merged = MergedTickets.model_validate({**valid_data(), "tickets": ["T10.01", "T2.11", "T2.02", "T1.30"]})

        assert merged.tickets == ["T1.30", "T2.02", "T2.11", "T10.01"]

    def test_none_becomes_the_default(self) -> None:
        merged = MergedTickets.model_validate({**valid_data(), "tickets": None})

        assert merged.tickets == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tickets", "T1.01", SEMergedTicketsInvalidTickets),
            ("tickets", ["T1.1"], SEMergedTicketsInvalidTickets),
            ("tickets", ["K01"], SEMergedTicketsInvalidTickets),
            ("tickets", [""], SEMergedTicketsInvalidTickets),
            ("tickets", [5], SEMergedTicketsInvalidTickets),
            ("tickets", ["T1.01", "T1.01"], SEMergedTicketsInvalidTickets),
            ("tickets", ["T1.01", " T1.01 "], SEMergedTicketsInvalidTickets),
            ("as_of", None, SEMergedTicketsInvalidAsOf),
            ("as_of", "", SEMergedTicketsInvalidAsOf),
            ("as_of", "today", SEMergedTicketsInvalidAsOf),
            ("as_of", "29/12/2026", SEMergedTicketsInvalidAsOf),
            ("as_of", "2026-13-01", SEMergedTicketsInvalidAsOf),
            ("as_of", 20261229, SEMergedTicketsInvalidAsOf),
            ("as_of", True, SEMergedTicketsInvalidAsOf),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            MergedTickets.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            MergedTickets.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        merged = MergedTickets.model_validate(valid_data())

        assert MergedTickets.model_validate(merged.model_dump()) == merged
        assert MergedTickets.model_validate_json(merged.model_dump_json()) == merged

    def test_the_model_is_frozen(self) -> None:
        merged = MergedTickets.model_validate(valid_data())

        with pytest.raises(ValidationError):
            merged.tickets = []

    @pytest.mark.parametrize("exception", [SEMergedTicketsInvalidAsOf, SEMergedTicketsInvalidTickets])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidMergedTicketsException)
        assert issubclass(SEInvalidMergedTicketsException, SEInvalidModelException)
