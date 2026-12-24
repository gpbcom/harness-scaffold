from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.issue.update.exception import (
    SEInvalidLinearIssueUpdateAnswerException,
    SELinearIssueUpdateAnswerInvalidIssueUpdate,
)
from hscaffold.model.extension.adapter.pm.linear.answer.issue.update.update import LinearIssueUpdateAnswer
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

VALID = {"issueUpdate": {"success": True, "issue": ISSUE}}


class TestLinearIssueUpdateAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearIssueUpdateAnswerException, ValidationError)):
            LinearIssueUpdateAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearIssueUpdateAnswer.model_validate(VALID)
        by_name = LinearIssueUpdateAnswer(issue_update=LinearIssuePayload.model_validate(VALID["issueUpdate"]))
        by_instance = LinearIssueUpdateAnswer(issue_update=answer.issue_update)
        assert by_name == answer
        assert by_instance == answer
        assert answer.issue_update.success is True
        assert answer.issue_update.issue is not None
        assert answer.issue_update.issue.identifier == "ENG-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearIssueUpdateAnswerInvalidIssueUpdate):
            LinearIssueUpdateAnswer.model_validate({"issueUpdate": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issueUpdate", None, SELinearIssueUpdateAnswerInvalidIssueUpdate),
            ("issueUpdate", "", SELinearIssueUpdateAnswerInvalidIssueUpdate),
            ("issueUpdate", "issueUpdate", SELinearIssueUpdateAnswerInvalidIssueUpdate),
            ("issueUpdate", 3, SELinearIssueUpdateAnswerInvalidIssueUpdate),
            ("issueUpdate", True, SELinearIssueUpdateAnswerInvalidIssueUpdate),
            ("issueUpdate", [], SELinearIssueUpdateAnswerInvalidIssueUpdate),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssueUpdateAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssueUpdateAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssueUpdateAnswerException, ValidationError)):
            LinearIssueUpdateAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearIssueUpdateAnswer.model_validate(VALID)
        assert set(answer.model_dump()) == {"issueUpdate"}
        assert LinearIssueUpdateAnswer.model_validate(answer.model_dump()) == answer
        assert LinearIssueUpdateAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearIssueUpdateAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.issue_update = answer.issue_update
