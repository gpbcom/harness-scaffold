from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.answer.answer import GitHubAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.creation.creation import CreateLabelAnswer
from hscaffold.model.extension.adapter.pm.github.answer.mutation.label.creation.exception import (
    SECreateLabelAnswerInvalidCreateLabel,
    SEInvalidCreateLabelAnswerException,
)
from hscaffold.model.extension.adapter.pm.github.payload.label.label import LabelPayload
from tests.model.extension.adapter.pm.github.helpers import a_label


class TestCreateLabelAnswer:
    def test_defaults(self) -> None:
        assert CreateLabelAnswer.DOCUMENT == "CreateLabel"
        assert issubclass(CreateLabelAnswer, GitHubAnswer)

        with pytest.raises(ValidationError):
            CreateLabelAnswer.model_validate({})

    def test_full_valid_construction(self) -> None:
        answer = CreateLabelAnswer.model_validate({"createLabel": {"label": a_label()}})

        payload = answer.create_label
        assert isinstance(payload, LabelPayload)
        assert payload.label.id == "label-1"
        assert payload.label.name == "bug"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SECreateLabelAnswerInvalidCreateLabel):
            CreateLabelAnswer.model_validate({"createLabel": None})

    @pytest.mark.parametrize("value", [None, True, 1, "payload", []])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SECreateLabelAnswerInvalidCreateLabel) as raised:
            CreateLabelAnswer.model_validate({"createLabel": value})

        assert isinstance(raised.value, SEInvalidCreateLabelAnswerException)
        assert isinstance(raised.value, SEInvalidModelException)

    @pytest.mark.parametrize(
        "wire",
        [
            {"createLabel": {"label": a_label()}, "extra": 1},
            {"createLabel": {"label": a_label(), "extra": 1}},
        ],
    )
    def test_rejects_unknown_keys(self, wire: Dict[str, JsonValue]) -> None:
        with pytest.raises(ValidationError):
            CreateLabelAnswer.model_validate(wire)

    def test_round_trip(self) -> None:
        answer = CreateLabelAnswer.model_validate({"createLabel": {"label": a_label()}})

        expected = {"createLabel": {"label": a_label()}}
        assert answer.model_dump() == expected
        assert CreateLabelAnswer.model_validate(answer.model_dump()) == answer
        assert CreateLabelAnswer.model_validate_json(answer.model_dump_json()) == answer
