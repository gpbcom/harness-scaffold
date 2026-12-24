from __future__ import annotations

from typing import Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.reference.exception import (
    SEInvalidReferenceNodeException,
    SEReferenceNodeInvalidId,
)
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from tests.model.extension.adapter.pm.github.helpers import a_reference


class TestReferenceNode:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            ReferenceNode.model_validate({})

    def test_full_valid_construction(self) -> None:
        reference = ReferenceNode.model_validate({"id": " node-1 "})
        assert reference.id == "node-1"
        assert reference == ReferenceNode(id="node-1")

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEReferenceNodeInvalidId):
            ReferenceNode.model_validate({"id": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", 1, SEReferenceNodeInvalidId),
            ("id", True, SEReferenceNodeInvalidId),
            ("id", [], SEReferenceNodeInvalidId),
            ("id", {}, SEReferenceNodeInvalidId),
            ("id", "", SEReferenceNodeInvalidId),
            ("id", "   ", SEReferenceNodeInvalidId),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            ReferenceNode.model_validate({**a_reference(), field: value})
        assert isinstance(raised.value, SEInvalidReferenceNodeException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReferenceNode.model_validate({**a_reference(), "title": "M1"})

    def test_round_trip(self) -> None:
        reference = ReferenceNode.model_validate(a_reference())
        assert reference.model_dump() == a_reference()
        assert ReferenceNode.model_validate(reference.model_dump()) == reference
        assert ReferenceNode.model_validate_json(reference.model_dump_json()) == reference
