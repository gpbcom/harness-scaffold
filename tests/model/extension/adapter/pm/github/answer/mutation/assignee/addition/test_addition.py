from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.addition.addition import AddAssigneesAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.addition.exception import (
    SEAddAssigneesAnswerInvalidAddAssigneesToAssignable,
    SEInvalidAddAssigneesAnswerException,
)
from hscaffold.model.extension.adapter.pm.github.payload.assignable.assignable import AssignablePayload
from tests.model.extension.adapter.pm.github.helpers import an_issue


class TestAddAssigneesAnswer:
    def test_defaults(self) -> None:
        assert AddAssigneesAnswer.DOCUMENT == "AddAssignees"
        assert issubclass(AddAssigneesAnswer, GitHubAnswer)

        with pytest.raises(ValidationError):
            AddAssigneesAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = AddAssigneesAnswer.model_validate({"addAssigneesToAssignable": {"assignable": an_issue()}})

        payload = answer.add_assignees_to_assignable
        assert isinstance(payload, AssignablePayload)
        assert payload.assignable.id == "issue-1"
        assert [user.login for user in payload.assignable.assignees.nodes] == ["octocat"]
        assert [label.name for label in payload.assignable.labels.nodes] == ["bug"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEAddAssigneesAnswerInvalidAddAssigneesToAssignable):
            AddAssigneesAnswer.model_validate({"addAssigneesToAssignable": None})

    @pytest.mark.parametrize("value", [None, True, 1, "payload", []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEAddAssigneesAnswerInvalidAddAssigneesToAssignable) as raised:
            AddAssigneesAnswer.model_validate({"addAssigneesToAssignable": value})

        assert isinstance(raised.value, SEInvalidAddAssigneesAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "wire",
        [
            {"addAssigneesToAssignable": {"assignable": an_issue()}, "extra": 1},
            {"addAssigneesToAssignable": {"assignable": an_issue(), "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, wire: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            AddAssigneesAnswer.model_validate(wire)

    def test_round_trip(self) -> None:
        answer = AddAssigneesAnswer.model_validate({"addAssigneesToAssignable": {"assignable": an_issue()}})

        expected = {"addAssigneesToAssignable": {"assignable": {**an_issue(), "projectItems": None}}}
        assert answer.model_dump() == expected
        assert AddAssigneesAnswer.model_validate(answer.model_dump()) == answer
        assert AddAssigneesAnswer.model_validate_json(answer.model_dump_json()) == answer
