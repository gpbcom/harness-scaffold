from __future__ import annotations

from typing import Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.status.exception import (
    SEInvalidStatusValueNodeException,
    SEStatusValueNodeInvalidName,
)
from hscaffold.model.extension.adapter.pm.github.node.status.status import StatusValueNode


class TestStatusValueNode:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            StatusValueNode.model_validate({})

    def test_full_valid_construction(self) -> None:
        status = StatusValueNode.model_validate({"name": " Ready "})
        assert status.name == "Ready"
        assert status == StatusValueNode(name="Ready")

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEStatusValueNodeInvalidName):
            StatusValueNode.model_validate({"name": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", 1, SEStatusValueNodeInvalidName),
            ("name", True, SEStatusValueNodeInvalidName),
            ("name", [], SEStatusValueNodeInvalidName),
            ("name", {}, SEStatusValueNodeInvalidName),
            ("name", "", SEStatusValueNodeInvalidName),
            ("name", "   ", SEStatusValueNodeInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            StatusValueNode.model_validate({**{"name": "Ready"}, field: value})
        assert isinstance(raised.value, SEInvalidStatusValueNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            StatusValueNode.model_validate({"name": "Ready", "optionId": "option-1"})

    def test_round_trip(self) -> None:
        status = StatusValueNode.model_validate({"name": "Ready"})
        assert status.model_dump() == {"name": "Ready"}
        assert StatusValueNode.model_validate(status.model_dump()) == status
        assert StatusValueNode.model_validate_json(status.model_dump_json()) == status
