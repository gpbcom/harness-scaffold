from __future__ import annotations

from typing import Dict, Optional

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.extension.adapter.ai.availability.exception import (
    SEToolAvailabilityInconsistent,
    SEToolAvailabilityInvalidHeadless,
    SEToolAvailabilityInvalidInstalled,
    SEToolAvailabilityInvalidVersion,
)


class TestToolAvailability:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"installed": True}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        availability = ToolAvailability.model_validate(values)
        assert availability.version is None
        assert availability.headless is False

    def test_full_valid_construction(self) -> None:
        availability = ToolAvailability.model_validate({"installed": True, "version": "  1.2.3 ", "headless": True})
        assert availability.installed is True
        assert availability.version == "1.2.3"
        assert availability.headless is True

    def test_a_tool_that_is_not_installed_is_valid_without_version_or_headless(self) -> None:
        availability = ToolAvailability.model_validate({"installed": False})
        assert availability.installed is False

    @pytest.mark.parametrize(("field", "default"), [("version", None), ("headless", False)])
    def test_none_becomes_the_default(self, values: Dict[str, JsonValue], field: str, default: Optional[bool]) -> None:
        values[field] = None
        availability = ToolAvailability.model_validate(values)
        assert getattr(availability, field) == default

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("installed", None, SEToolAvailabilityInvalidInstalled),
            ("installed", "yes", SEToolAvailabilityInvalidInstalled),
            ("installed", 1, SEToolAvailabilityInvalidInstalled),
            ("headless", "yes", SEToolAvailabilityInvalidHeadless),
            ("headless", 1, SEToolAvailabilityInvalidHeadless),
            ("headless", 0, SEToolAvailabilityInvalidHeadless),
            ("version", "", SEToolAvailabilityInvalidVersion),
            ("version", "   ", SEToolAvailabilityInvalidVersion),
            ("version", 3, SEToolAvailabilityInvalidVersion),
            ("version", True, SEToolAvailabilityInvalidVersion),
        ],
    )
    def test_rejects_bad_values(
        self,
        values: Dict[str, JsonValue],
        field: str,
        value: JsonValue,
        exception: type,
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            ToolAvailability.model_validate(values)

    @pytest.mark.parametrize(
        "extra",
        [{"headless": True}, {"version": "1.0"}, {"headless": True, "version": "1.0"}],
    )
    def test_a_tool_that_is_not_installed_cannot_have_headless_or_a_version(self, extra: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEToolAvailabilityInconsistent):
            ToolAvailability.model_validate({"installed": False, **extra})

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            ToolAvailability.model_validate(values)

    def test_round_trip(self) -> None:
        availability = ToolAvailability.model_validate({"installed": True, "version": "2.0", "headless": True})
        assert ToolAvailability.model_validate(availability.model_dump()) == availability

    def test_a_missing_installed_field_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            ToolAvailability.model_validate({})

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        availability = ToolAvailability.model_validate(values)
        with pytest.raises(ValidationError):
            availability.installed = False
