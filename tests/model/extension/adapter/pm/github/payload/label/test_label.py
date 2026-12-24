from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.payload.label.exception import (
    SEInvalidLabelPayloadException,
    SELabelPayloadInvalidLabel,
)
from hscaffold.model.extension.adapter.pm.github.payload.label.label import LabelPayload
from tests.model.extension.adapter.pm.github.helpers import a_label


def valid() -> Dict[str, JsonValue]:
    return {"label": a_label()}


class TestLabelPayload:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            LabelPayload.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = LabelPayload.model_validate(valid())
        by_name = LabelPayload(label=by_key.label)
        assert by_key == by_name
        assert by_key.label.id == "label-1"
        assert by_key.label.name == "bug"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELabelPayloadInvalidLabel):
            LabelPayload.model_validate({"label": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("label", None, SELabelPayloadInvalidLabel),
            ("label", "x", SELabelPayloadInvalidLabel),
            ("label", 3, SELabelPayloadInvalidLabel),
            ("label", True, SELabelPayloadInvalidLabel),
            ("label", [], SELabelPayloadInvalidLabel),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LabelPayload.model_validate({**valid(), field: value})
        assert isinstance(raised.value, SEInvalidLabelPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LabelPayload.model_validate({**valid(), "colour": "red"})
        with pytest.raises(ValidationError):
            LabelPayload.model_validate({"label": {**a_label(), "colour": "red"}})

    def test_round_trip(self) -> None:
        model = LabelPayload.model_validate(valid())
        assert model.model_dump() == valid()
        assert LabelPayload.model_validate(model.model_dump()) == model
        assert LabelPayload.model_validate_json(model.model_dump_json()) == model
