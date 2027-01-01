from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.lifecycle.override.side.exception import (
    SEFigureSideInvalidCost,
    SEFigureSideInvalidFindings,
    SEFigureSideInvalidRework,
    SEFigureSideInvalidTickets,
    SEFigureSideInvalidTimeS,
    SEFigureSideInvalidTokens,
    SEInvalidFigureSideException,
)
from hscaffold.model.module.lifecycle.override.side.side import FigureSide


class TestFigureSide:
    def test_defaults(self) -> None:
        side = FigureSide()

        assert side.tickets == []
        assert side.time_s is None
        assert side.tokens is None
        assert side.cost is None
        assert side.rework is None
        assert side.findings is None
        assert side.count == 0

    def test_full_valid_construction(self) -> None:
        side = FigureSide.model_validate(
            {"tickets": [" T1.02 ", "T1.01"], "time_s": 90, "tokens": 1200, "cost": 0.5, "rework": 2, "findings": 3}
        )

        assert side.tickets == ["T1.01", "T1.02"]
        assert side.time_s == 90
        assert side.tokens == 1200
        assert side.cost == 0.5
        assert side.rework == 2
        assert side.findings == 3

    def test_none_becomes_the_default(self) -> None:
        side = FigureSide.model_validate(
            {"tickets": None, "time_s": None, "tokens": None, "cost": None, "rework": None, "findings": None}
        )

        assert side == FigureSide()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tickets", "T1.01", SEFigureSideInvalidTickets),
            ("tickets", 5, SEFigureSideInvalidTickets),
            ("tickets", [5], SEFigureSideInvalidTickets),
            ("tickets", [None], SEFigureSideInvalidTickets),
            ("tickets", [""], SEFigureSideInvalidTickets),
            ("tickets", ["   "], SEFigureSideInvalidTickets),
            ("tickets", ["T1 01"], SEFigureSideInvalidTickets),
            ("tickets", ["T1.01\nT1.02"], SEFigureSideInvalidTickets),
            ("time_s", True, SEFigureSideInvalidTimeS),
            ("time_s", -1, SEFigureSideInvalidTimeS),
            ("time_s", "5", SEFigureSideInvalidTimeS),
            ("tokens", True, SEFigureSideInvalidTokens),
            ("tokens", -1, SEFigureSideInvalidTokens),
            ("tokens", "5", SEFigureSideInvalidTokens),
            ("cost", True, SEFigureSideInvalidCost),
            ("cost", -0.1, SEFigureSideInvalidCost),
            ("cost", "0.5", SEFigureSideInvalidCost),
            ("rework", True, SEFigureSideInvalidRework),
            ("rework", -1, SEFigureSideInvalidRework),
            ("rework", "1", SEFigureSideInvalidRework),
            ("findings", True, SEFigureSideInvalidFindings),
            ("findings", -1, SEFigureSideInvalidFindings),
            ("findings", "1", SEFigureSideInvalidFindings),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            FigureSide.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FigureSide.model_validate({"unknown": 1})

    def test_round_trip(self) -> None:
        side = FigureSide(tickets=["T1.01"], time_s=1, tokens=2, cost=0.25, rework=0, findings=4)

        assert FigureSide.model_validate(side.model_dump()) == side
        assert FigureSide.model_validate_json(side.model_dump_json()) == side

    def test_the_tickets_are_sorted_and_made_unique(self) -> None:
        side = FigureSide(tickets=["T2.01", "T1.01", "T2.01", " T1.01 "])

        assert side.tickets == ["T1.01", "T2.01"]

    def test_the_count_is_the_number_of_distinct_tickets(self) -> None:
        assert FigureSide(tickets=["T1.01", "T1.02", "T1.01"]).count == 2

    def test_zero_is_accepted_for_each_figure(self) -> None:
        side = FigureSide(time_s=0, tokens=0, cost=0.0, rework=0, findings=0)

        assert (side.time_s, side.tokens, side.cost, side.rework, side.findings) == (0, 0, 0.0, 0, 0)

    def test_the_lower_bounds_are_zero(self) -> None:
        assert FigureSide.TIME_S_MIN == 0
        assert FigureSide.TOKENS_MIN == 0
        assert FigureSide.COST_MIN == 0.0
        assert FigureSide.REWORK_MIN == 0
        assert FigureSide.FINDINGS_MIN == 0

    @pytest.mark.parametrize(
        "exception",
        [
            SEFigureSideInvalidCost,
            SEFigureSideInvalidFindings,
            SEFigureSideInvalidRework,
            SEFigureSideInvalidTickets,
            SEFigureSideInvalidTimeS,
            SEFigureSideInvalidTokens,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFigureSideException)
        assert issubclass(SEInvalidFigureSideException, SEInvalidModelException)
