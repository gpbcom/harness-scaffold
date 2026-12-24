from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.subissue.exception import (
    SEAddSubIssueAnswerInvalidAddSubIssue,
    SEInvalidAddSubIssueAnswerException,
)
from hscaffold.model.extension.adapter.pm.github.answer.mutation.issue.subissue.subissue import AddSubIssueAnswer
from hscaffold.model.extension.adapter.pm.github.payload.subissue.subissue import SubIssuePayload
from tests.model.extension.adapter.pm.github.helpers import a_reference


class TestAddSubIssueAnswer:
    def test_it_answers_the_add_sub_issue_document(self) -> None:
        assert AddSubIssueAnswer.DOCUMENT == "AddSubIssue"
        assert issubclass(AddSubIssueAnswer, GitHubAnswer)

    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            AddSubIssueAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = AddSubIssueAnswer.model_validate(
            {"addSubIssue": {"issue": a_reference("  parent-1  "), "subIssue": a_reference("child-1")}}
        )

        assert isinstance(answer.add_sub_issue, SubIssuePayload)
        assert answer.add_sub_issue.issue.id == "parent-1"
        assert answer.add_sub_issue.sub_issue.id == "child-1"
        assert AddSubIssueAnswer(add_sub_issue=answer.add_sub_issue) == answer

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEAddSubIssueAnswerInvalidAddSubIssue):
            AddSubIssueAnswer.model_validate({"addSubIssue": None})

    @pytest.mark.parametrize("value", [None, [], [{"issue": a_reference()}], "issue-1", "", 1, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEAddSubIssueAnswerInvalidAddSubIssue) as raised:
            AddSubIssueAnswer.model_validate({"addSubIssue": value})

        assert isinstance(raised.value, SEInvalidAddSubIssueAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "answer",
        [
            {"addSubIssue": {"issue": a_reference(), "subIssue": a_reference()}, "extra": 1},
            {"addSubIssue": {"issue": a_reference(), "subIssue": a_reference(), "extra": 1}},
            {"addSubIssue": {"issue": {**a_reference(), "extra": 1}, "subIssue": a_reference()}},
            {"addSubIssue": {"issue": a_reference(), "subIssue": {**a_reference(), "extra": 1}}},
        ],
    )
    def test_rejects_unknown_keys(self, answer: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            AddSubIssueAnswer.model_validate(answer)

    def test_round_trip(self) -> None:
        wire = {"addSubIssue": {"issue": a_reference("parent-1"), "subIssue": a_reference("child-1")}}

        answer = AddSubIssueAnswer.model_validate(wire)

        assert answer.model_dump() == wire
        assert AddSubIssueAnswer.model_validate(answer.model_dump()) == answer
        assert AddSubIssueAnswer.model_validate_json(answer.model_dump_json()) == answer
