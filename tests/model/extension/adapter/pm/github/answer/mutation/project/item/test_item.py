from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.item.exception import (
    SEAddProjectItemAnswerInvalidAddProjectV2ItemById,
    SEInvalidAddProjectItemAnswerException,
)
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.item.item import AddProjectItemAnswer
from hscaffold.model.extension.adapter.pm.github.payload.item.item import ItemPayload
from tests.model.extension.adapter.pm.github.helpers import a_reference


class TestAddProjectItemAnswer:
    def test_defaults(self) -> None:
        assert AddProjectItemAnswer.DOCUMENT == "AddProjectItem"
        assert issubclass(AddProjectItemAnswer, GitHubAnswer)

        with pytest.raises(ValidationError):
            AddProjectItemAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = AddProjectItemAnswer.model_validate({"addProjectV2ItemById": {"item": a_reference("item-1")}})

        payload = answer.add_project_v2_item_by_id
        assert isinstance(payload, ItemPayload)
        assert payload.item.id == "item-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEAddProjectItemAnswerInvalidAddProjectV2ItemById):
            AddProjectItemAnswer.model_validate({"addProjectV2ItemById": None})

    @pytest.mark.parametrize("value", [None, True, 1, "payload", []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEAddProjectItemAnswerInvalidAddProjectV2ItemById) as raised:
            AddProjectItemAnswer.model_validate({"addProjectV2ItemById": value})

        assert isinstance(raised.value, SEInvalidAddProjectItemAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "wire",
        [
            {"addProjectV2ItemById": {"item": a_reference("item-1")}, "extra": 1},
            {"addProjectV2ItemById": {"item": a_reference("item-1"), "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, wire: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            AddProjectItemAnswer.model_validate(wire)

    def test_round_trip(self) -> None:
        answer = AddProjectItemAnswer.model_validate({"addProjectV2ItemById": {"item": a_reference("item-1")}})

        expected = {"addProjectV2ItemById": {"item": a_reference("item-1")}}
        assert answer.model_dump() == expected
        assert AddProjectItemAnswer.model_validate(answer.model_dump()) == answer
        assert AddProjectItemAnswer.model_validate_json(answer.model_dump_json()) == answer
