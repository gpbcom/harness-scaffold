from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.payload.item.exception import (
    SEInvalidItemPayloadException,
    SEItemPayloadInvalidItem,
)
from hscaffold.model.extension.adapter.pm.github.payload.item.item import ItemPayload
from tests.model.extension.adapter.pm.github.helpers import a_reference


class TestItemPayload:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidItemPayloadException, ValidationError)):
            ItemPayload.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = ItemPayload.model_validate({"item": a_reference(" node-1 ")})
        by_name = ItemPayload(item=ReferenceNode.model_validate(a_reference()))
        assert by_key == by_name
        assert by_key.item.id == "node-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEItemPayloadInvalidItem):
            ItemPayload.model_validate({"item": None})

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEItemPayloadInvalidItem) as raised:
            ItemPayload.model_validate({"item": value})
        assert isinstance(raised.value, SEInvalidItemPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ItemPayload.model_validate({"item": a_reference(), "colour": "red"})
        with pytest.raises(ValidationError):
            ItemPayload.model_validate({"item": {**a_reference(), "colour": "red"}})

    def test_round_trip(self) -> None:
        payload = ItemPayload.model_validate({"item": a_reference()})
        assert payload.model_dump() == {"item": a_reference()}
        assert ItemPayload.model_validate(payload.model_dump()) == payload
        assert ItemPayload.model_validate_json(payload.model_dump_json()) == payload
