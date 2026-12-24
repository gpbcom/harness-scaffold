from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.update.exception import (
    SEInvalidUpdateIssueAnswerException,
    SEUpdateIssueAnswerInvalidUpdateIssue,
)
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.update.update import UpdateIssueAnswer
from hscaffold.model.extension.adapter.pm.github.payload.issue.issue import IssuePayload
from tests.model.extension.adapter.pm.github.helpers import an_issue


class TestUpdateIssueAnswer:
    def test_it_answers_the_update_issue_document(self) -> None:
        assert UpdateIssueAnswer.DOCUMENT == "UpdateIssue"
        assert issubclass(UpdateIssueAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            UpdateIssueAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = UpdateIssueAnswer.model_validate({"updateIssue": {"issue": an_issue(issue_id="  issue-7  ")}})

        assert isinstance(answer.update_issue, IssuePayload)
        assert answer.update_issue.issue.id == "issue-7"
        assert answer.update_issue.issue.title == "T1.01 First ticket"
        assert answer.update_issue.issue.project_items is None
        assert UpdateIssueAnswer(update_issue=answer.update_issue) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEUpdateIssueAnswerInvalidUpdateIssue):
            UpdateIssueAnswer.model_validate({"updateIssue": None})

    @pytest.mark.parametrize("value", [None, [], [{"issue": an_issue()}], "issue-1", "", 1, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEUpdateIssueAnswerInvalidUpdateIssue) as raised:
            UpdateIssueAnswer.model_validate({"updateIssue": value})

        assert isinstance(raised.value, SEInvalidUpdateIssueAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "answer",
        [
            {"updateIssue": {"issue": an_issue()}, "extra": 1},
            {"updateIssue": {"issue": an_issue(), "clientMutationId": "1"}},
            {"updateIssue": {"issue": {**an_issue(), "extra": 1}}},
        ],
    )
    def test_rejects_unknown_keys(self, answer: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            UpdateIssueAnswer.model_validate(answer)

    def test_round_trip(self) -> None:
        wire = {"updateIssue": {"issue": {**an_issue(), "projectItems": None}}}

        answer = UpdateIssueAnswer.model_validate(wire)

        assert answer.model_dump() == wire
        assert UpdateIssueAnswer.model_validate(answer.model_dump()) == answer
        assert UpdateIssueAnswer.model_validate_json(answer.model_dump_json()) == answer
