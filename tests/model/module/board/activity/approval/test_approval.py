from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception.base_exceptions import SEInvalidModelException
from hscaffold.model.module.board.activity.approval.approval import ActivityApprovalLine
from hscaffold.model.module.board.activity.approval.exception import (
    SEActivityApprovalLineInvalidAuthor,
    SEActivityApprovalLineInvalidKind,
    SEActivityApprovalLineInvalidPeople,
    SEActivityApprovalLineInvalidRoles,
    SEActivityApprovalLineInvalidTicket,
    SEInvalidActivityApprovalLineException,
)
from hscaffold.model.module.ticket.approval.enums import ApprovalKind


class TestActivityApprovalLine:
    REQUIRED: ClassVar[Dict[str, JsonValue]] = {"kind": "plan", "ticket": "T6.12"}
    VALID: ClassVar[Dict[str, JsonValue]] = {
        **REQUIRED,
        "author": "ada",
        "roles": ["reviewer"],
        "people": ["grace"],
    }

    def test_defaults(self) -> None:
        line = ActivityApprovalLine.model_validate(self.REQUIRED)
        assert (line.author, line.roles, line.people) == (None, [], [])
        assert ActivityApprovalLine.TICKET_ID_PATTERN == r"^T\d+\.\d+$"

    def test_full_valid_construction(self) -> None:
        line = ActivityApprovalLine(
            kind=ApprovalKind.PUSH,
            ticket=" T6.12 ",
            author=" ada ",
            roles=[" reviewer "],
            people=[" grace ", "alan"],
        )
        assert (line.kind, line.ticket, line.author) == (ApprovalKind.PUSH, "T6.12", "ada")
        assert (line.roles, line.people) == (["reviewer"], ["grace", "alan"])

    @pytest.mark.parametrize("field", ["author", "roles", "people"])
    def test_none_becomes_the_default(self, field: str) -> None:
        line = ActivityApprovalLine.model_validate({**self.REQUIRED, field: None})
        assert line == ActivityApprovalLine.model_validate(self.REQUIRED)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", None, SEActivityApprovalLineInvalidKind),
            ("kind", "merge", SEActivityApprovalLineInvalidKind),
            ("kind", "PLAN", SEActivityApprovalLineInvalidKind),
            ("kind", 3, SEActivityApprovalLineInvalidKind),
            ("ticket", None, SEActivityApprovalLineInvalidTicket),
            ("ticket", "", SEActivityApprovalLineInvalidTicket),
            ("ticket", "T6", SEActivityApprovalLineInvalidTicket),
            ("ticket", "E6.1", SEActivityApprovalLineInvalidTicket),
            ("ticket", 612, SEActivityApprovalLineInvalidTicket),
            ("author", "", SEActivityApprovalLineInvalidAuthor),
            ("author", "   ", SEActivityApprovalLineInvalidAuthor),
            ("author", 3, SEActivityApprovalLineInvalidAuthor),
            ("roles", "reviewer", SEActivityApprovalLineInvalidRoles),
            ("roles", [""], SEActivityApprovalLineInvalidRoles),
            ("roles", ["   "], SEActivityApprovalLineInvalidRoles),
            ("roles", [3], SEActivityApprovalLineInvalidRoles),
            ("roles", [None], SEActivityApprovalLineInvalidRoles),
            ("people", "grace", SEActivityApprovalLineInvalidPeople),
            ("people", [""], SEActivityApprovalLineInvalidPeople),
            ("people", [3], SEActivityApprovalLineInvalidPeople),
            ("people", [None], SEActivityApprovalLineInvalidPeople),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            ActivityApprovalLine.model_validate({**self.VALID, field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ActivityApprovalLine.model_validate({**self.VALID, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        line = ActivityApprovalLine.model_validate(self.VALID)
        with pytest.raises(ValidationError):
            line.ticket = "T6.13"

    def test_round_trip(self) -> None:
        line = ActivityApprovalLine.model_validate(self.VALID)
        dumped = line.model_dump(mode="json", by_alias=True)
        assert set(dumped) == {"kind", "ticket", "author", "roles", "people"}
        assert dumped["kind"] == "plan"
        assert ActivityApprovalLine.model_validate(dumped) == line

    @pytest.mark.parametrize(
        "exception",
        [
            SEActivityApprovalLineInvalidAuthor,
            SEActivityApprovalLineInvalidKind,
            SEActivityApprovalLineInvalidPeople,
            SEActivityApprovalLineInvalidRoles,
            SEActivityApprovalLineInvalidTicket,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: Type[SEInvalidModelException]) -> None:
        assert issubclass(exception, SEInvalidActivityApprovalLineException)
        assert issubclass(SEInvalidActivityApprovalLineException, SEInvalidModelException)
