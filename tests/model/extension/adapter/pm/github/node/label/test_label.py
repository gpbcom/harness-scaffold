from __future__ import annotations

from typing import Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.label.exception import (
    SEInvalidLabelNodeException,
    SELabelNodeInvalidId,
    SELabelNodeInvalidName,
)
from hscaffold.model.extension.adapter.pm.github.node.label.label import LabelNode
from tests.model.extension.adapter.pm.github.helpers import a_label


class TestLabelNode:
    def test_defaults(self) -> None:
        for missing in ("id", "name"):
            data = {key: value for key, value in a_label().items() if key != missing}
            with pytest.raises(ValidationError):
                LabelNode.model_validate(data)

    def test_full_valid_construction(self) -> None:
        label = LabelNode.model_validate({"id": " label-1 ", "name": " bug "})
        assert label.id == "label-1"
        assert label.name == "bug"
        assert label == LabelNode(id="label-1", name="bug")

    def test_none_becomes_the_default(self) -> None:
        for field, exception in (("id", SELabelNodeInvalidId), ("name", SELabelNodeInvalidName)):
            with pytest.raises(exception):
                LabelNode.model_validate({**a_label(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 1, SELabelNodeInvalidId),
            ("id", True, SELabelNodeInvalidId),
            ("id", [], SELabelNodeInvalidId),
            ("id", {}, SELabelNodeInvalidId),
            ("id", "", SELabelNodeInvalidId),
            ("id", "   ", SELabelNodeInvalidId),
            ("name", 1, SELabelNodeInvalidName),
            ("name", True, SELabelNodeInvalidName),
            ("name", [], SELabelNodeInvalidName),
            ("name", {}, SELabelNodeInvalidName),
            ("name", "", SELabelNodeInvalidName),
            ("name", "   ", SELabelNodeInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            LabelNode.model_validate({**a_label(), field: value})
        assert isinstance(raised.value, SEInvalidLabelNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            LabelNode.model_validate({**a_label(), "color": "red"})

    def test_round_trip(self) -> None:
        label = LabelNode.model_validate(a_label())
        assert label.model_dump() == a_label()
        assert LabelNode.model_validate(label.model_dump()) == label
        assert LabelNode.model_validate_json(label.model_dump_json()) == label
