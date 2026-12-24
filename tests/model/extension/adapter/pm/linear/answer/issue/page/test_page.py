from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.answer.issue.page.exception import (
    SEInvalidLinearIssuesAnswerException,
    SELinearIssuesAnswerInvalidIssues,
)
from hscaffold.model.extension.adapter.pm.linear.answer.issue.page.page import LinearIssuesAnswer
from hscaffold.model.extension.adapter.pm.linear.connection.page.page import LinearPage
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

VALID = {"issues": {"nodes": [ISSUE], "pageInfo": {"hasNextPage": True, "endCursor": "cursor-1"}}}


class TestLinearIssuesAnswer:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidLinearIssuesAnswerException, ValidationError)):
            LinearIssuesAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = LinearIssuesAnswer.model_validate(VALID)
        by_name = LinearIssuesAnswer(issues=LinearPage[LinearIssue].model_validate(VALID["issues"]))
        by_instance = LinearIssuesAnswer(issues=answer.issues)
        assert by_name == answer
        assert by_instance == answer
        assert len(answer.issues.nodes) == 1
        assert answer.issues.nodes[0].identifier == "ENG-1"
        assert answer.issues.page_info.has_next_page is True
        assert answer.issues.page_info.end_cursor == "cursor-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearIssuesAnswerInvalidIssues):
            LinearIssuesAnswer.model_validate({"issues": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("issues", None, SELinearIssuesAnswerInvalidIssues),
            ("issues", "", SELinearIssuesAnswerInvalidIssues),
            ("issues", "issues", SELinearIssuesAnswerInvalidIssues),
            ("issues", 3, SELinearIssuesAnswerInvalidIssues),
            ("issues", True, SELinearIssuesAnswerInvalidIssues),
            ("issues", [], SELinearIssuesAnswerInvalidIssues),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearIssuesAnswer.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearIssuesAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearIssuesAnswerException, ValidationError)):
            LinearIssuesAnswer.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearIssuesAnswer.model_validate(VALID)
        assert set(answer.model_dump()) == {"issues"}
        assert LinearIssuesAnswer.model_validate(answer.model_dump()) == answer
        assert LinearIssuesAnswer.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearIssuesAnswer.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.issues = answer.issues
