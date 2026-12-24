from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.removal.exception import (
    SEInvalidRemoveAssigneesAnswerException,
    SERemoveAssigneesAnswerInvalidRemoveAssigneesFromAssignable,
)
from hscaffold.model.extension.adapter.pm.github.answer.mutation.assignee.removal.removal import RemoveAssigneesAnswer
from hscaffold.model.extension.adapter.pm.github.payload.assignable.assignable import AssignablePayload
from tests.model.extension.adapter.pm.github.helpers import an_issue


class TestRemoveAssigneesAnswer:
    def test_defaults(self) -> None:
        assert RemoveAssigneesAnswer.DOCUMENT == "RemoveAssignees"
        assert issubclass(RemoveAssigneesAnswer, GitHubAnswer)

        with pytest.raises(ValidationError):
            RemoveAssigneesAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = RemoveAssigneesAnswer.model_validate({"removeAssigneesFromAssignable": {"assignable": an_issue()}})

        payload = answer.remove_assignees_from_assignable
        assert isinstance(payload, AssignablePayload)
        assert payload.assignable.id == "issue-1"
        assert [user.login for user in payload.assignable.assignees.nodes] == ["octocat"]
        assert [label.name for label in payload.assignable.labels.nodes] == ["bug"]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SERemoveAssigneesAnswerInvalidRemoveAssigneesFromAssignable):
            RemoveAssigneesAnswer.model_validate({"removeAssigneesFromAssignable": None})

    @pytest.mark.parametrize("value", [None, True, 1, "payload", []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SERemoveAssigneesAnswerInvalidRemoveAssigneesFromAssignable) as raised:
            RemoveAssigneesAnswer.model_validate({"removeAssigneesFromAssignable": value})

        assert isinstance(raised.value, SEInvalidRemoveAssigneesAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "wire",
        [
            {"removeAssigneesFromAssignable": {"assignable": an_issue()}, "extra": 1},
            {"removeAssigneesFromAssignable": {"assignable": an_issue(), "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, wire: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            RemoveAssigneesAnswer.model_validate(wire)

    def test_round_trip(self) -> None:
        answer = RemoveAssigneesAnswer.model_validate({"removeAssigneesFromAssignable": {"assignable": an_issue()}})

        expected = {"removeAssigneesFromAssignable": {"assignable": {**an_issue(), "projectItems": None}}}
        assert answer.model_dump() == expected
        assert RemoveAssigneesAnswer.model_validate(answer.model_dump()) == answer
        assert RemoveAssigneesAnswer.model_validate_json(answer.model_dump_json()) == answer
