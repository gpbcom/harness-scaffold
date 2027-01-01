from __future__ import annotations

# Standard library imports
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.lifecycle.override.figure.exception import (
    SEInvalidProposalFiguresException,
    SEProposalFiguresInvalidOthers,
    SEProposalFiguresInvalidShaped,
    SEProposalFiguresSharedTicket,
)
from hscaffold.model.module.lifecycle.override.figure.figure import ProposalFigures
from hscaffold.model.module.lifecycle.override.side.side import FigureSide


class TestProposalFigures:
    def test_defaults(self) -> None:
        figures = ProposalFigures()

        assert figures.shaped == FigureSide()
        assert figures.others == FigureSide()

    def test_full_valid_construction(self) -> None:
        figures = ProposalFigures.model_validate(
            {"shaped": {"tickets": ["T1.01"], "tokens": 10}, "others": FigureSide(tickets=["T1.02"])}
        )

        assert figures.shaped == FigureSide(tickets=["T1.01"], tokens=10)
        assert figures.others == FigureSide(tickets=["T1.02"])

    def test_none_becomes_the_default(self) -> None:
        figures = ProposalFigures.model_validate({"shaped": None, "others": None})

        assert figures == ProposalFigures()

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("shaped", 5, SEProposalFiguresInvalidShaped),
            ("shaped", True, SEProposalFiguresInvalidShaped),
            ("shaped", "T1.01", SEProposalFiguresInvalidShaped),
            ("shaped", ["T1.01"], SEProposalFiguresInvalidShaped),
            ("others", 5, SEProposalFiguresInvalidOthers),
            ("others", True, SEProposalFiguresInvalidOthers),
            ("others", "T1.01", SEProposalFiguresInvalidOthers),
            ("others", ["T1.01"], SEProposalFiguresInvalidOthers),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            ProposalFigures.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ProposalFigures.model_validate({"unknown": 1})

    def test_round_trip(self) -> None:
        figures = ProposalFigures(
            shaped=FigureSide(tickets=["T1.01"], time_s=5), others=FigureSide(tickets=["T1.02"], cost=1.5)
        )

        assert ProposalFigures.model_validate(figures.model_dump()) == figures
        assert ProposalFigures.model_validate_json(figures.model_dump_json()) == figures

    def test_it_is_not_measured_without_a_shaped_ticket(self) -> None:
        assert not ProposalFigures(others=FigureSide(tickets=["T1.02"])).measured

    def test_it_is_measured_with_a_shaped_ticket(self) -> None:
        assert ProposalFigures(shaped=FigureSide(tickets=["T1.01"])).measured

    def test_the_text_of_an_unmeasured_figure_is_fixed(self) -> None:
        assert ProposalFigures.NOT_MEASURED == "not measured"

    def test_a_ticket_on_both_sides_is_refused(self) -> None:
        with pytest.raises(SEProposalFiguresSharedTicket):
            ProposalFigures(
                shaped=FigureSide(tickets=["T1.01", "T1.02"]), others=FigureSide(tickets=["T1.02", "T1.03"])
            )

    @pytest.mark.parametrize(
        "exception",
        [SEProposalFiguresInvalidOthers, SEProposalFiguresInvalidShaped, SEProposalFiguresSharedTicket],
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidProposalFiguresException)
        assert issubclass(SEInvalidProposalFiguresException, SEInvalidModelException)
