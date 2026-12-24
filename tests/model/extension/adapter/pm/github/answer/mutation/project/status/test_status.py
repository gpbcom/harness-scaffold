from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.status.exception import (
    SEInvalidSetStatusAnswerException,
    SESetStatusAnswerInvalidUpdateProjectV2ItemFieldValue,
)
from hscaffold.model.extension.adapter.pm.github.answer.mutation.project.status.status import SetStatusAnswer
from hscaffold.model.extension.adapter.pm.github.payload.status.status import StatusPayload
from tests.model.extension.adapter.pm.github.helpers import a_reference


class TestSetStatusAnswer:
    def test_defaults(self) -> None:
        assert SetStatusAnswer.DOCUMENT == "SetStatus"
        assert issubclass(SetStatusAnswer, GitHubAnswer)

        with pytest.raises(ValidationError):
            SetStatusAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = SetStatusAnswer.model_validate(
            {"updateProjectV2ItemFieldValue": {"projectV2Item": a_reference("item-1")}}
        )

        payload = answer.update_project_v2_item_field_value
        assert isinstance(payload, StatusPayload)
        assert payload.project_v2_item.id == "item-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SESetStatusAnswerInvalidUpdateProjectV2ItemFieldValue):
            SetStatusAnswer.model_validate({"updateProjectV2ItemFieldValue": None})

    @pytest.mark.parametrize("value", [None, True, 1, "payload", []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SESetStatusAnswerInvalidUpdateProjectV2ItemFieldValue) as raised:
            SetStatusAnswer.model_validate({"updateProjectV2ItemFieldValue": value})

        assert isinstance(raised.value, SEInvalidSetStatusAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "wire",
        [
            {"updateProjectV2ItemFieldValue": {"projectV2Item": a_reference("item-1")}, "extra": 1},
            {"updateProjectV2ItemFieldValue": {"projectV2Item": a_reference("item-1"), "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, wire: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            SetStatusAnswer.model_validate(wire)

    def test_round_trip(self) -> None:
        answer = SetStatusAnswer.model_validate(
            {"updateProjectV2ItemFieldValue": {"projectV2Item": a_reference("item-1")}}
        )

        expected = {"updateProjectV2ItemFieldValue": {"projectV2Item": a_reference("item-1")}}
        assert answer.model_dump() == expected
        assert SetStatusAnswer.model_validate(answer.model_dump()) == answer
        assert SetStatusAnswer.model_validate_json(answer.model_dump_json()) == answer
