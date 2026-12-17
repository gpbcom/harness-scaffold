from __future__ import annotations

from typing import Dict

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.extension.adapter.ai.description.description import AdapterDescription
from hscaffold.model.extension.adapter.ai.description.exception import (
    SEAdapterDescriptionInvalidCapabilities,
    SEAdapterDescriptionInvalidId,
    SEAdapterDescriptionInvalidName,
    SEAdapterDescriptionInvalidScopes,
)
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability


class TestAdapterDescription:
    @pytest.fixture
    def values(self) -> Dict[str, JsonValue]:
        return {"id": "claude-code", "name": "Claude Code", "scopes": ["project", "global"]}

    def test_defaults(self, values: Dict[str, JsonValue]) -> None:
        description = AdapterDescription.model_validate(values)
        assert description.capabilities == []

    def test_full_valid_construction(self) -> None:
        description = AdapterDescription.model_validate(
            {
                "id": "  claude-code ",
                "name": "  Claude Code ",
                "scopes": ["project", AiToolScope.GLOBAL],
                "capabilities": ["instructions", AdapterCapability.TOOL_LIMITS, "structured-output"],
            }
        )
        assert description.id == "claude-code"
        assert description.name == "Claude Code"
        assert description.scopes == [AiToolScope.PROJECT, AiToolScope.GLOBAL]
        assert description.capabilities == [
            AdapterCapability.INSTRUCTIONS,
            AdapterCapability.TOOL_LIMITS,
            AdapterCapability.STRUCTURED_OUTPUT,
        ]

    def test_none_becomes_the_default(self, values: Dict[str, JsonValue]) -> None:
        values["capabilities"] = None
        assert AdapterDescription.model_validate(values).capabilities == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("id", "Claude_Code", SEAdapterDescriptionInvalidId),
            ("id", "claude_code", SEAdapterDescriptionInvalidId),
            ("id", "-x", SEAdapterDescriptionInvalidId),
            ("id", "x-", SEAdapterDescriptionInvalidId),
            ("id", "a--b", SEAdapterDescriptionInvalidId),
            ("id", "", SEAdapterDescriptionInvalidId),
            ("id", "   ", SEAdapterDescriptionInvalidId),
            ("id", None, SEAdapterDescriptionInvalidId),
            ("id", True, SEAdapterDescriptionInvalidId),
            ("id", 7, SEAdapterDescriptionInvalidId),
            ("name", "", SEAdapterDescriptionInvalidName),
            ("name", "   ", SEAdapterDescriptionInvalidName),
            ("name", None, SEAdapterDescriptionInvalidName),
            ("name", True, SEAdapterDescriptionInvalidName),
            ("name", 7, SEAdapterDescriptionInvalidName),
            ("scopes", [], SEAdapterDescriptionInvalidScopes),
            ("scopes", None, SEAdapterDescriptionInvalidScopes),
            ("scopes", "project", SEAdapterDescriptionInvalidScopes),
            ("scopes", ["project", "project"], SEAdapterDescriptionInvalidScopes),
            ("scopes", ["project", AiToolScope.PROJECT], SEAdapterDescriptionInvalidScopes),
            ("scopes", ["user"], SEAdapterDescriptionInvalidScopes),
            ("scopes", [True], SEAdapterDescriptionInvalidScopes),
            ("capabilities", "hooks", SEAdapterDescriptionInvalidCapabilities),
            ("capabilities", ["hooks", "hooks"], SEAdapterDescriptionInvalidCapabilities),
            ("capabilities", ["hooks", AdapterCapability.HOOKS], SEAdapterDescriptionInvalidCapabilities),
            ("capabilities", ["telepathy"], SEAdapterDescriptionInvalidCapabilities),
            ("capabilities", [3], SEAdapterDescriptionInvalidCapabilities),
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
            AdapterDescription.model_validate(values)

    def test_rejects_unknown_keys(self, values: Dict[str, JsonValue]) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            AdapterDescription.model_validate(values)

    def test_round_trip(self, values: Dict[str, JsonValue]) -> None:
        values["capabilities"] = ["hooks", "tiers"]
        description = AdapterDescription.model_validate(values)
        assert AdapterDescription.model_validate(description.model_dump()) == description

    @pytest.mark.parametrize("missing", ["id", "name", "scopes"])
    def test_a_missing_required_field_is_refused(self, values: Dict[str, JsonValue], missing: str) -> None:
        del values[missing]
        with pytest.raises(ValidationError):
            AdapterDescription.model_validate(values)

    def test_the_model_is_frozen(self, values: Dict[str, JsonValue]) -> None:
        description = AdapterDescription.model_validate(values)
        with pytest.raises(ValidationError):
            description.name = "other"
