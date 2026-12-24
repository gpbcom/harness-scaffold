from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.tool.label.exception import (
    SEInvalidToolLabelException,
    SEToolLabelInvalidId,
    SEToolLabelInvalidName,
)
from hscaffold.model.extension.adapter.pm.tool.label.label import ToolLabel

VALID = {"id": "42", "name": "Bug"}


class TestToolLabel:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                ToolLabel.model_validate(data)

    def test_full_valid_construction(self) -> None:
        label = ToolLabel(id=" 42 ", name=" Bug ")
        assert label.id == "42"
        assert label.name == "Bug"

    @pytest.mark.parametrize(("field", "exception"), [("id", SEToolLabelInvalidId), ("name", SEToolLabelInvalidName)])
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            ToolLabel.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SEToolLabelInvalidId),
            ("id", "   ", SEToolLabelInvalidId),
            ("id", 3, SEToolLabelInvalidId),
            ("id", True, SEToolLabelInvalidId),
            ("name", "", SEToolLabelInvalidName),
            ("name", "   ", SEToolLabelInvalidName),
            ("name", 3, SEToolLabelInvalidName),
            ("name", True, SEToolLabelInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ToolLabel.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidToolLabelException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidToolLabelException, ValidationError)):
            ToolLabel.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        label = ToolLabel.model_validate(VALID)
        assert label.model_dump() == VALID
        assert ToolLabel.model_validate(label.model_dump()) == label
        assert ToolLabel.model_validate_json(label.model_dump_json()) == label

    def test_the_model_is_frozen(self) -> None:
        label = ToolLabel.model_validate(VALID)
        with pytest.raises(ValidationError):
            label.name = VALID["name"]
