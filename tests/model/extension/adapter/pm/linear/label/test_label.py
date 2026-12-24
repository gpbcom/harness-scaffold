from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.label.exception import (
    SEInvalidLinearLabelException,
    SELinearLabelInvalidId,
    SELinearLabelInvalidName,
)
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel

VALID = {"id": "label-1", "name": "bug"}


class TestLinearLabel:
    def test_defaults(self) -> None:
        for missing in VALID:
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                LinearLabel.model_validate(data)

    def test_full_valid_construction(self) -> None:
        label = LinearLabel(id=" label-1 ", name=" bug ")
        assert label.id == "label-1"
        assert label.name == "bug"
        assert label == LinearLabel.model_validate(VALID)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("id", SELinearLabelInvalidId), ("name", SELinearLabelInvalidName)],
    )
    def test_none_becomes_the_default(self, field: str, exception: type) -> None:
        with pytest.raises(exception):
            LinearLabel.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "", SELinearLabelInvalidId),
            ("id", "   ", SELinearLabelInvalidId),
            ("id", 3, SELinearLabelInvalidId),
            ("id", True, SELinearLabelInvalidId),
            ("id", ["a"], SELinearLabelInvalidId),
            ("name", "", SELinearLabelInvalidName),
            ("name", "   ", SELinearLabelInvalidName),
            ("name", 3, SELinearLabelInvalidName),
            ("name", True, SELinearLabelInvalidName),
            ("name", {"a": "b"}, SELinearLabelInvalidName),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearLabel.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearLabelException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearLabelException, ValidationError)):
            LinearLabel.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        label = LinearLabel.model_validate(VALID)
        assert set(label.model_dump()) == {"id", "name"}
        assert LinearLabel.model_validate(label.model_dump()) == label
        assert LinearLabel.model_validate_json(label.model_dump_json()) == label

    def test_the_model_is_frozen(self) -> None:
        label = LinearLabel.model_validate(VALID)
        with pytest.raises(ValidationError):
            label.name = "other"
