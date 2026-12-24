from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.removal.exception import (
    SEInvalidRemoveLabelsAnswerException,
    SERemoveLabelsAnswerInvalidRemoveLabelsFromLabelable,
)
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.removal.removal import RemoveLabelsAnswer
from hscaffold.model.extension.adapter.pm.github.payload.mutation.mutation import MutationPayload


class TestRemoveLabelsAnswer:
    def test_defaults(self) -> None:
        assert RemoveLabelsAnswer.DOCUMENT == "RemoveLabels"
        assert issubclass(RemoveLabelsAnswer, GitHubAnswer)

        with pytest.raises(ValidationError):
            RemoveLabelsAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = RemoveLabelsAnswer.model_validate({"removeLabelsFromLabelable": {"clientMutationId": None}})

        payload = answer.remove_labels_from_labelable
        assert isinstance(payload, MutationPayload)
        assert payload.client_mutation_id is None

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SERemoveLabelsAnswerInvalidRemoveLabelsFromLabelable):
            RemoveLabelsAnswer.model_validate({"removeLabelsFromLabelable": None})

    @pytest.mark.parametrize("value", [None, True, 1, "payload", []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SERemoveLabelsAnswerInvalidRemoveLabelsFromLabelable) as raised:
            RemoveLabelsAnswer.model_validate({"removeLabelsFromLabelable": value})

        assert isinstance(raised.value, SEInvalidRemoveLabelsAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "wire",
        [
            {"removeLabelsFromLabelable": {"clientMutationId": None}, "extra": 1},
            {"removeLabelsFromLabelable": {"clientMutationId": None, "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, wire: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            RemoveLabelsAnswer.model_validate(wire)

    def test_round_trip(self) -> None:
        answer = RemoveLabelsAnswer.model_validate({"removeLabelsFromLabelable": {"clientMutationId": None}})

        expected = {"removeLabelsFromLabelable": {"clientMutationId": None}}
        assert answer.model_dump() == expected
        assert RemoveLabelsAnswer.model_validate(answer.model_dump()) == answer
        assert RemoveLabelsAnswer.model_validate_json(answer.model_dump_json()) == answer
