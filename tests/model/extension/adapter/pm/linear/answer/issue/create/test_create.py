from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.issue.create.create import LinearIssueCreateAnswer
from hscaffold.model.extension.adapter.pm.linear.answer.issue.create.exception import (
    SEInvalidLinearIssueCreateAnswerException,
    SELinearIssueCreateAnswerInvalidIssueCreate,
)
from hscaffold.model.extension.adapter.pm.linear.payload.issue.issue import LinearIssuePayload

ISSUE = {
    "id": "issue-1",
    "identifier": "ENG-1",
    "title": "Add the login page",
    "description": "The body of the issue.",
    "url": "https://linear.app/acme/issue/ENG-1",
    "priority": 2,
    "state": {"id": "state-1", "name": "Todo", "type": "unstarted"},
    "assignee": {"id": "user-1", "name": "Ada Lovelace", "displayName": "ada", "email": "ada@example.com"},
    "project": {"id": "project-1", "name": "Phase 1", "state": "started"},
    "parent": {"id": "issue-0", "title": "The epic"},
    "labels": {"nodes": [{"id": "label-1", "name": "feature"}]},
    "inverseRelations": {"nodes": [{"type": "blocks", "issue": {"id": "issue-2", "title": "The blocker"}}]},
}

VALID = {"issueCreate": {"success": True, "issue": ISSUE}}


class TestLinearIssueCreateAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearIssueCreateAnswerException, ValidationError)):
            LinearIssueCreateAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearIssueCreateAnswer.model_validate(VALID)
        by_name = LinearIssueCreateAnswer(issue_create=LinearIssuePayload.model_validate(VALID["issueCreate"]))
        by_instance = LinearIssueCreateAnswer(issue_create=answer.issue_create)
        assert by_name == answer
        assert by_instance == answer
        assert answer.issue_create.success is True
        assert answer.issue_create.issue is not None
        assert answer.issue_create.issue.identifier == "ENG-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearIssueCreateAnswerInvalidIssueCreate):
            LinearIssueCreateAnswer.model_validate({"issueCreate": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issueCreate", None, SELinearIssueCreateAnswerInvalidIssueCreate),
            ("issueCreate", "", SELinearIssueCreateAnswerInvalidIssueCreate),
            ("issueCreate", "issueCreate", SELinearIssueCreateAnswerInvalidIssueCreate),
            ("issueCreate", 3, SELinearIssueCreateAnswerInvalidIssueCreate),
            ("issueCreate", True, SELinearIssueCreateAnswerInvalidIssueCreate),
            ("issueCreate", [], SELinearIssueCreateAnswerInvalidIssueCreate),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueCreateAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueCreateAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueCreateAnswerException, ValidationError)):
            LinearIssueCreateAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearIssueCreateAnswer.model_validate(VALID)
        assert set(answer.model_dump()) == {"issueCreate"}
        assert LinearIssueCreateAnswer.model_validate(answer.model_dump()) == answer
        assert LinearIssueCreateAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearIssueCreateAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.issue_create = answer.issue_create
