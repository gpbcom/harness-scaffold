from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.exception import (
    SEInvalidLackException,
    SELackInvalidCapability,
    SELackInvalidMessage,
    SELackInvalidReplacement,
)
from hscaffold.model.extension.adapter.ai.lack.lack import Lack

VALID = {"capability": "hooks", "replacement": "a git hook", "message": "This tool has no hooks."}


class TestLack:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                Lack.model_validate(data)

    def test_full_valid_construction(self) -> None:
        lack = Lack(capability=AdapterCapability.TOOL_LIMITS, replacement=" a rule ", message=" Say so. ")
        assert lack.capability is AdapterCapability.TOOL_LIMITS
        assert lack.replacement == "a rule"
        assert lack.message == "Say so."

    def test_none_becomes_the_default(self) -> None:
        for field in VALID:
            with pytest.raises((SEInvalidLackException, ValidationError)):
                Lack.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("capability", "telepathy", SELackInvalidCapability),
            ("capability", 3, SELackInvalidCapability),
            ("replacement", "", SELackInvalidReplacement),
            ("replacement", "   ", SELackInvalidReplacement),
            ("replacement", 3, SELackInvalidReplacement),
            ("message", "", SELackInvalidMessage),
            ("message", "   ", SELackInvalidMessage),
            ("message", 3, SELackInvalidMessage),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            Lack.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLackException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLackException, ValidationError)):
            Lack.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        lack = Lack.model_validate(VALID)
        assert Lack.model_validate(lack.model_dump()) == lack
        assert Lack.model_validate_json(lack.model_dump_json()) == lack

    def test_the_model_is_frozen(self) -> None:
        lack = Lack.model_validate(VALID)
        with pytest.raises(ValidationError):
            lack.message = "x"
