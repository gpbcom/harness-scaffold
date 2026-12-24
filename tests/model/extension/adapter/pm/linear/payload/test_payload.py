from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.payload.exception import (
    SEInvalidLinearPayloadException,
    SELinearPayloadInvalidSuccess,
)
from hscaffold.model.extension.adapter.pm.linear.payload.payload import LinearPayload

VALID = {"success": True}
REQUIRED = ("success",)


class TestLinearPayload:
    def test_defaults(self) -> None:
        assert LinearPayload(success=True) == LinearPayload.model_validate(VALID)
        for missing in REQUIRED:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                LinearPayload.model_validate(data)

    def test_full_valid_construction(self) -> None:
        item = LinearPayload(success=False)
        assert item.success is False

    def test_none_becomes_the_default(self) -> None:
        for field in REQUIRED:
            with pytest.raises((SEInvalidLinearPayloadException, ValidationError)):
                LinearPayload.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("success", 0, SELinearPayloadInvalidSuccess),
            ("success", 1, SELinearPayloadInvalidSuccess),
            ("success", "true", SELinearPayloadInvalidSuccess),
            ("success", "false", SELinearPayloadInvalidSuccess),
            ("success", "", SELinearPayloadInvalidSuccess),
            ("success", None, SELinearPayloadInvalidSuccess),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearPayload.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearPayloadException, ValidationError)):
            LinearPayload.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        item = LinearPayload.model_validate(VALID)
        assert set(item.model_dump()) == {"success"}
        assert item.model_dump() == VALID
        assert LinearPayload.model_validate(item.model_dump()) == item
        assert LinearPayload.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = LinearPayload.model_validate(VALID)
        with pytest.raises(ValidationError):
            item.success = False
