from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.creation.creation import CreateIssueAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.creation.exception import (
    SECreateIssueAnswerInvalidCreateIssue,
    SEInvalidCreateIssueAnswerException,
)
from hscaffold.model.extension.adapter.pm.github.payload.issue.issue import IssuePayload
from tests.model.extension.adapter.pm.github.helpers import an_issue


class TestCreateIssueAnswer:
    def test_it_answers_the_create_issue_document(self) -> None:
        assert CreateIssueAnswer.DOCUMENT == "CreateIssue"
        assert issubclass(CreateIssueAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            CreateIssueAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = CreateIssueAnswer.model_validate({"createIssue": {"issue": an_issue(issue_id="  issue-7  ")}})

        assert isinstance(answer.create_issue, IssuePayload)
        assert answer.create_issue.issue.id == "issue-7"
        assert answer.create_issue.issue.title == "T1.01 First ticket"
        assert answer.create_issue.issue.project_items is None
        assert CreateIssueAnswer(create_issue=answer.create_issue) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SECreateIssueAnswerInvalidCreateIssue):
            CreateIssueAnswer.model_validate({"createIssue": None})

    @pytest.mark.parametrize("value", [None, [], [{"issue": an_issue()}], "issue-1", "", 1, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SECreateIssueAnswerInvalidCreateIssue) as raised:
            CreateIssueAnswer.model_validate({"createIssue": value})

        assert isinstance(raised.value, SEInvalidCreateIssueAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "answer",
        [
            {"createIssue": {"issue": an_issue()}, "extra": 1},
            {"createIssue": {"issue": an_issue(), "clientMutationId": "1"}},
            {"createIssue": {"issue": {**an_issue(), "extra": 1}}},
        ],
    )
    def test_rejects_unknown_keys(self, answer: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            CreateIssueAnswer.model_validate(answer)

    def test_round_trip(self) -> None:
        wire = {"createIssue": {"issue": {**an_issue(), "projectItems": None}}}

        answer = CreateIssueAnswer.model_validate(wire)

        assert answer.model_dump() == wire
        assert CreateIssueAnswer.model_validate(answer.model_dump()) == answer
        assert CreateIssueAnswer.model_validate_json(answer.model_dump_json()) == answer
