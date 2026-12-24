from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.closure.closure import CloseIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.closure.exception import (
    SECloseIssueAnswerInvalidCloseIssue,
    SEInvalidCloseIssueAnswerException,
)
from hscaffold.model.extension.adapter.pm.github.payload.issue.issue import IssuePayload
from tests.model.extension.adapter.pm.github.helpers import an_issue


class TestCloseIssueAnswer:
    def test_it_answers_the_close_issue_document(self) -> None:
        assert CloseIssueAnswer.DOCUMENT == "CloseIssue"
        assert issubclass(CloseIssueAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            CloseIssueAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = CloseIssueAnswer.model_validate({"closeIssue": {"issue": an_issue(issue_id="  issue-7  ")}})

        assert isinstance(answer.close_issue, IssuePayload)
        assert answer.close_issue.issue.id == "issue-7"
        assert answer.close_issue.issue.title == "T1.01 First ticket"
        assert answer.close_issue.issue.project_items is None
        assert CloseIssueAnswer(close_issue=answer.close_issue) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SECloseIssueAnswerInvalidCloseIssue):
            CloseIssueAnswer.model_validate({"closeIssue": None})

    @pytest.mark.parametrize("value", [None, [], [{"issue": an_issue()}], "issue-1", "", 1, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SECloseIssueAnswerInvalidCloseIssue) as raised:
            CloseIssueAnswer.model_validate({"closeIssue": value})

        assert isinstance(raised.value, SEInvalidCloseIssueAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "answer",
        [
            {"closeIssue": {"issue": an_issue()}, "extra": 1},
            {"closeIssue": {"issue": an_issue(), "clientMutationId": "1"}},
            {"closeIssue": {"issue": {**an_issue(), "extra": 1}}},
        ],
    )
    def test_rejects_unknown_keys(self, answer: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            CloseIssueAnswer.model_validate(answer)

    def test_round_trip(self) -> None:
        wire = {"closeIssue": {"issue": {**an_issue(), "projectItems": None}}}

        answer = CloseIssueAnswer.model_validate(wire)

        assert answer.model_dump() == wire
        assert CloseIssueAnswer.model_validate(answer.model_dump()) == answer
        assert CloseIssueAnswer.model_validate_json(answer.model_dump_json()) == answer
