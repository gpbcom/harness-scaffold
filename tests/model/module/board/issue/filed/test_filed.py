from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.git.issue.issue import GitIssue
from hscaffold.model.module.board.issue.enums import CustomerIssueKind
from hscaffold.model.module.board.issue.filed.exception import (
    SEFiledCustomerIssueBoardMismatch,
    SEFiledCustomerIssueInvalidBoardProblem,
    SEFiledCustomerIssueInvalidFlag,
    SEFiledCustomerIssueInvalidLabels,
    SEInvalidFiledCustomerIssueException,
)
from hscaffold.model.module.board.issue.filed.filed import FiledCustomerIssue

ISSUE = {"number": 7, "address": "https://example.org/issues/7"}
VALID = {
    "issue": ISSUE,
    "kind": "bug",
    "labels": ["USER-REPORTED-BUG", "needs-maintainer-approval"],
    "awaiting_approval": True,
    "on_board": True,
}


class TestFiledCustomerIssue:
    def test_defaults(self) -> None:
        filed = FiledCustomerIssue.model_validate(VALID)
        assert filed.board_problem is None

    def test_full_valid_construction(self) -> None:
        filed = FiledCustomerIssue.model_validate(
            {**VALID, "kind": "feature", "labels": [" a ", "b"], "on_board": False, "board_problem": " no token "}
        )
        assert filed.issue == GitIssue.model_validate(ISSUE)
        assert filed.kind is CustomerIssueKind.FEATURE
        assert filed.labels == ["a", "b"]
        assert filed.awaiting_approval is True
        assert filed.on_board is False
        assert filed.board_problem == "no token"

    def test_none_becomes_the_default(self) -> None:
        assert FiledCustomerIssue.model_validate({**VALID, "board_problem": None}).board_problem is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("labels", [], SEFiledCustomerIssueInvalidLabels),
            ("labels", "a", SEFiledCustomerIssueInvalidLabels),
            ("labels", None, SEFiledCustomerIssueInvalidLabels),
            ("labels", [""], SEFiledCustomerIssueInvalidLabels),
            ("labels", ["a", " "], SEFiledCustomerIssueInvalidLabels),
            ("labels", [3], SEFiledCustomerIssueInvalidLabels),
            ("labels", ["a", "a"], SEFiledCustomerIssueInvalidLabels),
            ("labels", ["a", " a "], SEFiledCustomerIssueInvalidLabels),
            ("awaiting_approval", 1, SEFiledCustomerIssueInvalidFlag),
            ("awaiting_approval", "true", SEFiledCustomerIssueInvalidFlag),
            ("awaiting_approval", None, SEFiledCustomerIssueInvalidFlag),
            ("on_board", 0, SEFiledCustomerIssueInvalidFlag),
            ("on_board", "yes", SEFiledCustomerIssueInvalidFlag),
            ("board_problem", "", SEFiledCustomerIssueInvalidBoardProblem),
            ("board_problem", "  ", SEFiledCustomerIssueInvalidBoardProblem),
            ("board_problem", 3, SEFiledCustomerIssueInvalidBoardProblem),
            ("board_problem", True, SEFiledCustomerIssueInvalidBoardProblem),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            FiledCustomerIssue.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidFiledCustomerIssueException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidFiledCustomerIssueException, ValidationError)):
            FiledCustomerIssue.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        filed = FiledCustomerIssue.model_validate({**VALID, "on_board": False, "board_problem": "no token"})
        dumped = filed.model_dump(mode="json")
        assert dumped["kind"] == "bug"
        assert dumped["issue"] == ISSUE
        assert FiledCustomerIssue.model_validate(dumped) == filed
        assert FiledCustomerIssue.model_validate_json(filed.model_dump_json()) == filed

    def test_a_board_problem_on_an_item_that_is_on_the_board_is_refused(self) -> None:
        with pytest.raises(SEFiledCustomerIssueBoardMismatch) as raised:
            FiledCustomerIssue.model_validate({**VALID, "on_board": True, "board_problem": "no token"})
        assert isinstance(raised.value, SEInvalidFiledCustomerIssueException)

    def test_an_issue_off_the_board_may_carry_a_board_problem(self) -> None:
        filed = FiledCustomerIssue.model_validate({**VALID, "on_board": False, "board_problem": "no token"})
        assert filed.board_problem == "no token"

    def test_an_issue_off_the_board_may_carry_no_board_problem(self) -> None:
        assert FiledCustomerIssue.model_validate({**VALID, "on_board": False}).board_problem is None

    def test_the_model_is_frozen(self) -> None:
        filed = FiledCustomerIssue.model_validate(VALID)
        with pytest.raises(ValidationError):
            filed.on_board = False  # type: ignore[misc]
