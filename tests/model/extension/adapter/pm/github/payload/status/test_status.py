from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.github.node.reference.reference import ReferenceNode
from hscaffold.model.extension.adapter.pm.github.payload.status.exception import (
    SEInvalidStatusPayloadException,
    SEStatusPayloadInvalidProjectV2Item,
)
from hscaffold.model.extension.adapter.pm.github.payload.status.status import StatusPayload
from tests.model.extension.adapter.pm.github.helpers import a_reference


class TestStatusPayload:
    def test_defaults(self) -> None:
        with pytest.raises((SEInvalidStatusPayloadException, ValidationError)):
            StatusPayload.model_validate({})

    def test_full_valid_construction(self) -> None:
        by_key = StatusPayload.model_validate({"projectV2Item": a_reference(" node-1 ")})
        by_name = StatusPayload(project_v2_item=ReferenceNode.model_validate(a_reference()))
        assert by_key == by_name
        assert by_key.project_v2_item.id == "node-1"

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SEStatusPayloadInvalidProjectV2Item):
            StatusPayload.model_validate({"projectV2Item": None})

    @pytest.mark.parametrize("value", [[], "x", 3, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SEStatusPayloadInvalidProjectV2Item) as raised:
            StatusPayload.model_validate({"projectV2Item": value})
        assert isinstance(raised.value, SEInvalidStatusPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            StatusPayload.model_validate({"projectV2Item": a_reference(), "colour": "red"})
        with pytest.raises(ValidationError):
            StatusPayload.model_validate({"projectV2Item": {**a_reference(), "colour": "red"}})

    def test_round_trip(self) -> None:
        payload = StatusPayload.model_validate({"projectV2Item": a_reference()})
        assert payload.model_dump() == {"projectV2Item": a_reference()}
        assert StatusPayload.model_validate(payload.model_dump()) == payload
        assert StatusPayload.model_validate_json(payload.model_dump_json()) == payload
