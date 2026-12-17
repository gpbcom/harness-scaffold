from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.description.description import ToolDescription
from hscaffold.model.extension.adapter.pm.description.exception import (
    SEInvalidToolDescriptionException,
    SEToolDescriptionInvalidCapabilities,
    SEToolDescriptionInvalidInterfaceVersion,
    SEToolDescriptionInvalidToolId,
)
from hscaffold.model.extension.adapter.pm.enums import PmCapability

VALID = {"tool-id": "github", "interface-version": "1.0", "capabilities": ["labels", "assignees"]}


class TestToolDescription:
    def test_defaults(self) -> None:
        description = ToolDescription(tool_id="github", interface_version="1.0")
        assert description.capabilities == []
        for missing in ("tool-id", "interface-version"):
            data = {key: value for key, value in VALID.items() if key != missing}
            with pytest.raises(ValidationError):
                ToolDescription.model_validate(data)

    def test_full_valid_construction(self) -> None:
        description = ToolDescription(
            tool_id=" github ",
            interface_version=" 1.0 ",
            capabilities=[PmCapability.TRANSITIONS, PmCapability.LABELS, PmCapability.ASSIGNEES],
        )
        assert description.tool_id == "github"
        assert description.interface_version == "1.0"
        assert description.capabilities == [PmCapability.TRANSITIONS, PmCapability.LABELS, PmCapability.ASSIGNEES]

    def test_capabilities_keep_their_order(self) -> None:
        description = ToolDescription.model_validate(VALID)
        assert description.capabilities == [PmCapability.LABELS, PmCapability.ASSIGNEES]

    def test_none_becomes_the_default(self) -> None:
        description = ToolDescription.model_validate({**VALID, "capabilities": None})
        assert description.capabilities == []
        for field in ("tool-id", "interface-version"):
            with pytest.raises((SEInvalidToolDescriptionException, ValidationError)):
                ToolDescription.model_validate({**VALID, field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("tool-id", "", SEToolDescriptionInvalidToolId),
            ("tool-id", "   ", SEToolDescriptionInvalidToolId),
            ("tool-id", 3, SEToolDescriptionInvalidToolId),
            ("interface-version", "", SEToolDescriptionInvalidInterfaceVersion),
            ("interface-version", "   ", SEToolDescriptionInvalidInterfaceVersion),
            ("interface-version", 3, SEToolDescriptionInvalidInterfaceVersion),
            ("capabilities", "labels", SEToolDescriptionInvalidCapabilities),
            ("capabilities", 3, SEToolDescriptionInvalidCapabilities),
            ("capabilities", ["telepathy"], SEToolDescriptionInvalidCapabilities),
            ("capabilities", ["labels", "labels"], SEToolDescriptionInvalidCapabilities),
            ("capabilities", ["labels", PmCapability.LABELS], SEToolDescriptionInvalidCapabilities),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            ToolDescription.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidToolDescriptionException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidToolDescriptionException, ValidationError)):
            ToolDescription.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        description = ToolDescription.model_validate(VALID)
        assert description.model_dump()["tool-id"] == "github"
        assert description.model_dump()["interface-version"] == "1.0"
        assert ToolDescription.model_validate(description.model_dump()) == description
        assert ToolDescription.model_validate_json(description.model_dump_json()) == description

    def test_the_model_is_frozen(self) -> None:
        description = ToolDescription.model_validate(VALID)
        with pytest.raises(ValidationError):
            description.tool_id = "x"
