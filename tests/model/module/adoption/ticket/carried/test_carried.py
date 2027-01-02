from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.carried.exception import (
    SECarriedTicketInvalidCard,
    SECarriedTicketInvalidCarried,
    SECarriedTicketInvalidDone,
    SECarriedTicketInvalidFolder,
    SECarriedTicketInvalidIntegrated,
    SECarriedTicketInvalidNextCommand,
    SECarriedTicketInvalidOwnFiles,
    SECarriedTicketInvalidPullRequest,
    SECarriedTicketInvalidSource,
    SECarriedTicketInvalidStage,
    SECarriedTicketInvalidTasks,
    SECarriedTicketInvalidTicket,
    SECarriedTicketInvalidTitle,
    SECarriedTicketTooManyIntegrated,
    SEInvalidCarriedTicketException,
)
from hscaffold.model.module.adoption.ticket.enums import CardCheck, CarrySource, CarryStage, DoneCheck


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "ticket": "T1.01",
        "source": "erp",
        "stage": "stopped",
        "title": "Create a customer",
        "folder": "docs/tickets/T1.01",
        "next_command": "/ticket-run T1.01",
    }
    data.update(changes)
    return data


def a_ticket(**changes: JsonValue) -> CarriedTicket:
    return CarriedTicket.model_validate(a_data(**changes))


class TestCarriedTicket:
    def test_defaults(self) -> None:
        ticket = a_ticket()
        assert ticket.source is CarrySource.ERP
        assert ticket.stage is CarryStage.STOPPED
        assert ticket.tasks == 0
        assert ticket.integrated == []
        assert ticket.own_files == []
        assert ticket.card is CardCheck.NOT_CHECKED
        assert ticket.pull_request is None
        assert ticket.carried is False
        assert ticket.done is DoneCheck.NOT_CHECKED

    def test_full_valid_construction(self) -> None:
        ticket = CarriedTicket(
            ticket=" T12.34 ",
            source=CarrySource.BOOTSTRAP,
            stage=CarryStage.PULL_REQUEST,
            title="  Create a customer  ",
            folder=" docs/tickets/T12.34 ",
            tasks=5,
            integrated=[" K01 ", "K02", "K03"],
            own_files=[" src/a.py ", "tests/test_a.py"],
            next_command=" /ticket-run T12.34 ",
            card=CardCheck.SEVERAL,
            pull_request=" 722 ",
            carried=True,
            done=DoneCheck.OPEN,
        )
        assert ticket.ticket == "T12.34"
        assert ticket.title == "Create a customer"
        assert ticket.folder == "docs/tickets/T12.34"
        assert ticket.tasks == 5
        assert ticket.integrated == ["K01", "K02", "K03"]
        assert ticket.own_files == ["src/a.py", "tests/test_a.py"]
        assert ticket.next_command == "/ticket-run T12.34"
        assert ticket.card is CardCheck.SEVERAL
        assert ticket.pull_request == "722"
        assert ticket.carried is True
        assert ticket.done is DoneCheck.OPEN

    def test_none_becomes_the_default(self) -> None:
        ticket = a_ticket(
            tasks=None, integrated=None, own_files=None, card=None, pull_request=None, carried=None, done=None
        )
        assert ticket == a_ticket()

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("ticket", None, SECarriedTicketInvalidTicket),
            ("ticket", "", SECarriedTicketInvalidTicket),
            ("ticket", "t1.01", SECarriedTicketInvalidTicket),
            ("ticket", "1.01", SECarriedTicketInvalidTicket),
            ("ticket", "T1.1", SECarriedTicketInvalidTicket),
            ("ticket", "T123.01", SECarriedTicketInvalidTicket),
            ("ticket", "T1.001", SECarriedTicketInvalidTicket),
            ("ticket", 3, SECarriedTicketInvalidTicket),
            ("source", None, SECarriedTicketInvalidSource),
            ("source", "", SECarriedTicketInvalidSource),
            ("source", "other", SECarriedTicketInvalidSource),
            ("source", True, SECarriedTicketInvalidSource),
            ("stage", None, SECarriedTicketInvalidStage),
            ("stage", "", SECarriedTicketInvalidStage),
            ("stage", "done", SECarriedTicketInvalidStage),
            ("stage", 3, SECarriedTicketInvalidStage),
            ("title", None, SECarriedTicketInvalidTitle),
            ("title", "", SECarriedTicketInvalidTitle),
            ("title", "   ", SECarriedTicketInvalidTitle),
            ("title", 3, SECarriedTicketInvalidTitle),
            ("folder", None, SECarriedTicketInvalidFolder),
            ("folder", "", SECarriedTicketInvalidFolder),
            ("folder", "/docs/tickets/T1.01", SECarriedTicketInvalidFolder),
            ("folder", "docs\\tickets\\T1.01", SECarriedTicketInvalidFolder),
            ("folder", "docs/../T1.01", SECarriedTicketInvalidFolder),
            ("folder", "./docs/tickets/T1.01", SECarriedTicketInvalidFolder),
            ("folder", "docs/./T1.01", SECarriedTicketInvalidFolder),
            ("folder", 3, SECarriedTicketInvalidFolder),
            ("tasks", -1, SECarriedTicketInvalidTasks),
            ("tasks", True, SECarriedTicketInvalidTasks),
            ("tasks", False, SECarriedTicketInvalidTasks),
            ("tasks", 1.5, SECarriedTicketInvalidTasks),
            ("tasks", "three", SECarriedTicketInvalidTasks),
            ("integrated", "K01", SECarriedTicketInvalidIntegrated),
            ("integrated", [3], SECarriedTicketInvalidIntegrated),
            ("integrated", [None], SECarriedTicketInvalidIntegrated),
            ("integrated", [""], SECarriedTicketInvalidIntegrated),
            ("integrated", ["   "], SECarriedTicketInvalidIntegrated),
            ("integrated", ["K01", " K01 "], SECarriedTicketInvalidIntegrated),
            ("own_files", "src/a.py", SECarriedTicketInvalidOwnFiles),
            ("own_files", [3], SECarriedTicketInvalidOwnFiles),
            ("own_files", [""], SECarriedTicketInvalidOwnFiles),
            ("own_files", ["   "], SECarriedTicketInvalidOwnFiles),
            ("next_command", None, SECarriedTicketInvalidNextCommand),
            ("next_command", "", SECarriedTicketInvalidNextCommand),
            ("next_command", "   ", SECarriedTicketInvalidNextCommand),
            ("next_command", 3, SECarriedTicketInvalidNextCommand),
            ("card", "", SECarriedTicketInvalidCard),
            ("card", "two", SECarriedTicketInvalidCard),
            ("card", True, SECarriedTicketInvalidCard),
            ("pull_request", "", SECarriedTicketInvalidPullRequest),
            ("pull_request", "   ", SECarriedTicketInvalidPullRequest),
            ("pull_request", 722, SECarriedTicketInvalidPullRequest),
            ("pull_request", True, SECarriedTicketInvalidPullRequest),
            ("carried", "yes", SECarriedTicketInvalidCarried),
            ("carried", 1, SECarriedTicketInvalidCarried),
            ("carried", 0, SECarriedTicketInvalidCarried),
            ("done", "", SECarriedTicketInvalidDone),
            ("done", "closed", SECarriedTicketInvalidDone),
            ("done", True, SECarriedTicketInvalidDone),
            ("done", 1, SECarriedTicketInvalidDone),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception) as caught:
            a_ticket(**{field: bad})
        assert isinstance(caught.value, SEInvalidCarriedTicketException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_ticket(colour="red")

    def test_round_trip(self) -> None:
        ticket = a_ticket(
            tasks=2, integrated=["K01"], own_files=["src/a.py"], card="found", pull_request="722", done="open"
        )
        assert CarriedTicket.model_validate(ticket.model_dump(mode="json")) == ticket

    @pytest.mark.parametrize("check", list(DoneCheck))
    @pytest.mark.parametrize("as_value", [False, True])
    def test_a_done_check_is_accepted_as_a_member_or_its_value(self, check: DoneCheck, as_value: bool) -> None:
        given = check.value if as_value else check
        assert CarriedTicket.model_validate({**a_data(), "done": given}).done is check

    def test_as_many_integrated_tasks_as_the_plan_holds_are_accepted(self) -> None:
        assert a_ticket(tasks=2, integrated=["K01", "K02"]).integrated == ["K01", "K02"]

    @pytest.mark.parametrize(("tasks", "integrated"), [(0, ["K01"]), (1, ["K01", "K02"])])
    def test_more_integrated_tasks_than_the_plan_holds_are_refused(self, tasks: int, integrated: JsonValue) -> None:
        with pytest.raises(SECarriedTicketTooManyIntegrated) as caught:
            a_ticket(tasks=tasks, integrated=integrated)
        assert isinstance(caught.value, SEInvalidCarriedTicketException)

    def test_a_carried_ticket_cannot_be_changed(self) -> None:
        ticket = a_ticket()
        field = "title"
        with pytest.raises(ValidationError):
            setattr(ticket, field, "Another title")

    def test_the_model_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidCarriedTicketException, SEInvalidModelException)
