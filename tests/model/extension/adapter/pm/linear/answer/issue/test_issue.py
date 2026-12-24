from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.issue.exception import (
    SEInvalidLinearIssueAnswerException,
    SELinearIssueAnswerInvalidIssue,
)
from hscaffold.model.extension.adapter.pm.linear.answer.issue.issue import LinearIssueAnswer
from hscaffold.model.extension.adapter.pm.linear.issue.issue import LinearIssue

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

VALID = {"issue": ISSUE}


class TestLinearIssueAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearIssueAnswerException, ValidationError)):
            LinearIssueAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearIssueAnswer.model_validate(VALID)
        by_name = LinearIssueAnswer(issue=LinearIssue.model_validate(VALID["issue"]))
        by_instance = LinearIssueAnswer(issue=answer.issue)
        assert by_name == answer
        assert by_instance == answer
        assert answer.issue.identifier == "ENG-1"
        assert answer.issue.state.name == "Todo"
        assert answer.issue.labels.nodes[0].name == "feature"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearIssueAnswerInvalidIssue):
            LinearIssueAnswer.model_validate({"issue": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issue", None, SELinearIssueAnswerInvalidIssue),
            ("issue", "", SELinearIssueAnswerInvalidIssue),
            ("issue", "issue", SELinearIssueAnswerInvalidIssue),
            ("issue", 3, SELinearIssueAnswerInvalidIssue),
            ("issue", True, SELinearIssueAnswerInvalidIssue),
            ("issue", [], SELinearIssueAnswerInvalidIssue),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueAnswerException, ValidationError)):
            LinearIssueAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearIssueAnswer.model_validate(VALID)
        assert set(answer.model_dump()) == {"issue"}
        assert LinearIssueAnswer.model_validate(answer.model_dump()) == answer
        assert LinearIssueAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearIssueAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.issue = answer.issue
