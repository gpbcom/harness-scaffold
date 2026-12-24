from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.activity.person.exception import (
    SEActivityPersonBlockDuplicateTicket,
    SEActivityPersonBlockInvalidName,
    SEActivityPersonBlockInvalidPersonId,
    SEActivityPersonBlockInvalidRoles,
    SEActivityPersonBlockInvalidTickets,
    SEInvalidActivityPersonBlockException,
)
from hscaffold.model.module.board.activity.person.person import ActivityPersonBlock
from hscaffold.model.module.board.activity.ticket.ticket import ActivityTicketLine


class TestActivityPersonBlock:
    REQUIRED: ClassVar[Dict[str, JsonValue]] = {"person_id": "ada", "name": "Ada Lovelace"}
    TICKET: ClassVar[Dict[str, JsonValue]] = {"roadmap-id": "T6.12", "title": "Work in progress", "state": "running"}
    VALID: ClassVar[Dict[str, JsonValue]] = {**REQUIRED, "roles": ["developer"], "tickets": [TICKET]}

    def test_defaults(self) -> None:
        block = ActivityPersonBlock.model_validate(self.REQUIRED)
        assert (block.roles, block.tickets) == ([], [])

    def test_full_valid_construction(self) -> None:
        ticket = ActivityTicketLine.model_validate(self.TICKET)
        other = ActivityTicketLine.model_validate({**self.TICKET, "roadmap-id": "T6.13"})
        block = ActivityPersonBlock(
            person_id=" ada ", name=" Ada Lovelace ", roles=[" developer "], tickets=[ticket, other]
        )
        assert (block.person_id, block.name, block.roles) == ("ada", "Ada Lovelace", ["developer"])
        assert block.tickets == [ticket, other]

    @pytest.mark.parametrize("field", ["roles", "tickets"])
    def test_none_becomes_the_default(self, field: str) -> None:
        block = ActivityPersonBlock.model_validate({**self.REQUIRED, field: None})
        assert block == ActivityPersonBlock.model_validate(self.REQUIRED)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("person_id", None, SEActivityPersonBlockInvalidPersonId),
            ("person_id", "", SEActivityPersonBlockInvalidPersonId),
            ("person_id", "   ", SEActivityPersonBlockInvalidPersonId),
            ("person_id", 3, SEActivityPersonBlockInvalidPersonId),
            ("name", None, SEActivityPersonBlockInvalidName),
            ("name", "", SEActivityPersonBlockInvalidName),
            ("name", "   ", SEActivityPersonBlockInvalidName),
            ("name", 3, SEActivityPersonBlockInvalidName),
            ("roles", "developer", SEActivityPersonBlockInvalidRoles),
            ("roles", [""], SEActivityPersonBlockInvalidRoles),
            ("roles", [3], SEActivityPersonBlockInvalidRoles),
            ("roles", [None], SEActivityPersonBlockInvalidRoles),
            ("tickets", "T6.12", SEActivityPersonBlockInvalidTickets),
            ("tickets", 3, SEActivityPersonBlockInvalidTickets),
            ("tickets", ["T6.12"], SEActivityPersonBlockInvalidTickets),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ActivityPersonBlock.model_validate({**self.VALID, field: bad})

    def test_a_ticket_listed_twice_is_refused(self) -> None:
        with pytest.raises(SEActivityPersonBlockDuplicateTicket):
            ActivityPersonBlock.model_validate(
                {**self.VALID, "tickets": [self.TICKET, {**self.TICKET, "title": "Another title"}]}
            )

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ActivityPersonBlock.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        block = ActivityPersonBlock.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            block.name = "Grace"

    def test_round_trip(self) -> None:
        block = ActivityPersonBlock.model_validate(self.VALID)
        dumped = block.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"person-id", "name", "roles", "tickets"}
        assert dumped["tickets"][0]["roadmap-id"] == "T6.12"
        assert ActivityPersonBlock.model_validate(dumped) == block

    @pytest.mark.parametrize(
        "exception",
        [
            SEActivityPersonBlockDuplicateTicket,
            SEActivityPersonBlockInvalidName,
            SEActivityPersonBlockInvalidPersonId,
            SEActivityPersonBlockInvalidRoles,
            SEActivityPersonBlockInvalidTickets,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidActivityPersonBlockException)
        assert issubclass(SEInvalidActivityPersonBlockException, SEInvalidModelException)
