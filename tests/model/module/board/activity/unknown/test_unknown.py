from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine
from hscaffold.model.module.board.activity.unknown.exception import (
    SEActivityUnknownLineInvalidAccount,
    SEActivityUnknownLineInvalidTicket,
    SEInvalidActivityUnknownLineException,
)
from hscaffold.model.module.board.activity.unknown.unknown import ActivityUnknownLine


class TestActivityUnknownLine:
    TICKET: ClassVar[Dict[str, JsonValue]] = {"roadmap-id": "T6.12", "title": "Work in progress", "state": "running"}
    VALID: ClassVar[Dict[str, JsonValue]] = {"account": "octocat", "ticket": TICKET}

    def test_defaults(self) -> None:
        line = ActivityUnknownLine.model_validate(self.VALID)
        assert line.account == "octocat"
        assert line.ticket == ActivityTicketLine.model_validate(self.TICKET)

    def test_full_valid_construction(self) -> None:
        ticket = ActivityTicketLine.model_validate({**self.TICKET, "claim-age-s": 60})
        line = ActivityUnknownLine(account=" octocat ", ticket=ticket)
        assert (line.account, line.ticket) == ("octocat", ticket)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("account", SEActivityUnknownLineInvalidAccount),
            ("ticket", SEActivityUnknownLineInvalidTicket),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ActivityUnknownLine.model_validate({**self.VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("account", "", SEActivityUnknownLineInvalidAccount),
            ("account", "   ", SEActivityUnknownLineInvalidAccount),
            ("account", 3, SEActivityUnknownLineInvalidAccount),
            ("ticket", "T6.12", SEActivityUnknownLineInvalidTicket),
            ("ticket", 3, SEActivityUnknownLineInvalidTicket),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ActivityUnknownLine.model_validate({**self.VALID, field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ActivityUnknownLine.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        line = ActivityUnknownLine.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            line.account = "other"

    def test_round_trip(self) -> None:
        line = ActivityUnknownLine.model_validate(self.VALID)
        dumped = line.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"account", "ticket"}
        assert dumped["ticket"]["roadmap-id"] == "T6.12"
        assert ActivityUnknownLine.model_validate(dumped) == line

    @pytest.mark.parametrize("exception", [SEActivityUnknownLineInvalidAccount, SEActivityUnknownLineInvalidTicket])
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidActivityUnknownLineException)
        assert issubclass(SEInvalidActivityUnknownLineException, SEInvalidModelException)
