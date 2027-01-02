from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from typing import Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CarrySource, CarryStage
from hscaffold.model.module.adoption.ticket.live.live import LiveRun
from hscaffold.model.module.adoption.ticket.preview.exception import (
    SECarryPreviewDuplicateTicket,
    SECarryPreviewInvalidCardsChecked,
    SECarryPreviewInvalidLiveRuns,
    SECarryPreviewInvalidPullRequestsChecked,
    SECarryPreviewInvalidTickets,
    SEInvalidCarryPreviewException,
)
from hscaffold.model.module.adoption.ticket.preview.preview import CarryPreview


def a_ticket(ticket: str = "T1.01", source: CarrySource = CarrySource.ERP) -> CarriedTicket:
    return CarriedTicket(
        ticket=ticket,
        source=source,
        stage=CarryStage.APPROVED,
        title="Create a customer",
        folder=f"docs/tickets/{ticket}",
        next_command=f"/ticket-run {ticket}",
    )


def a_run() -> LiveRun:
    return LiveRun(
        ticket="T1.02",
        source=CarrySource.ERP,
        run=".git/erp/run-1",
        changed=datetime(2026, 12, 3, 10, 15, 2, tzinfo=UTC),
    )


class TestCarryPreview:
    def test_defaults(self) -> None:
        preview = CarryPreview()
        assert preview.tickets == []
        assert preview.live_runs == []
        assert preview.cards_checked is False
        assert preview.pull_requests_checked is False

    def test_full_valid_construction(self) -> None:
        tickets = [a_ticket("T1.01"), a_ticket("T1.02")]
        runs = [a_run()]
        preview = CarryPreview(tickets=tickets, live_runs=runs, cards_checked=True, pull_requests_checked=True)
        assert preview.tickets == tickets
        assert preview.live_runs == runs
        assert preview.cards_checked is True
        assert preview.pull_requests_checked is True

    def test_none_becomes_the_default(self) -> None:
        preview = CarryPreview.model_validate(
            {"tickets": None, "live_runs": None, "cards_checked": None, "pull_requests_checked": None}
        )
        assert preview == CarryPreview()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("tickets", "T1.01", SECarryPreviewInvalidTickets),
            ("tickets", 3, SECarryPreviewInvalidTickets),
            ("tickets", [3], SECarryPreviewInvalidTickets),
            ("tickets", ["T1.01"], SECarryPreviewInvalidTickets),
            ("live_runs", "run-1", SECarryPreviewInvalidLiveRuns),
            ("live_runs", 3, SECarryPreviewInvalidLiveRuns),
            ("live_runs", [3], SECarryPreviewInvalidLiveRuns),
            ("cards_checked", "yes", SECarryPreviewInvalidCardsChecked),
            ("cards_checked", 1, SECarryPreviewInvalidCardsChecked),
            ("pull_requests_checked", "yes", SECarryPreviewInvalidPullRequestsChecked),
            ("pull_requests_checked", 0, SECarryPreviewInvalidPullRequestsChecked),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as caught:
            CarryPreview.model_validate({field: bad})
        assert isinstance(caught.value, SEInvalidCarryPreviewException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CarryPreview.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        preview = CarryPreview(tickets=[a_ticket()], live_runs=[a_run()], cards_checked=True)
        assert CarryPreview.model_validate(preview.model_dump(mode="json")) == preview

    @pytest.mark.parametrize("source", list(CarrySource))
    def test_two_entries_for_one_ticket_are_refused(self, source: CarrySource) -> None:
        with pytest.raises(SECarryPreviewDuplicateTicket) as caught:
            CarryPreview(tickets=[a_ticket(), a_ticket(source=source)])
        assert isinstance(caught.value, SEInvalidCarryPreviewException)

    def test_the_model_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidCarryPreviewException, SEInvalidModelException)
