from __future__ import annotations

from typing import Dict, Type, Union

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.managed.settings.enums import SettingsFormat
from hscaffold.model.engine.managed.settings.spec.exception import (
    SEInvalidSettingsSpecException,
    SESettingsSpecInvalidFormat,
    SESettingsSpecInvalidPath,
    SESettingsSpecInvalidServers,
    SESettingsSpecInvalidToolList,
)
from hscaffold.model.engine.managed.settings.spec.spec import SettingsSpec

Values = Dict[str, JsonValue]


class TestSettingsSpec:
    @pytest.fixture
    def values(self) -> Values:
        return {"path": ".codex/config.toml", "format": "toml", "servers": "mcp_servers", "tool-list": "enabled_tools"}

    def test_defaults(self) -> None:
        spec = SettingsSpec.model_validate({"path": ".mcp.json", "format": "json"})
        assert spec.servers is None
        assert spec.tool_list is None
        assert SettingsSpec.model_fields["path"].is_required()
        assert SettingsSpec.model_fields["format"].is_required()

    def test_full_valid_construction(self, values: Values) -> None:
        spec = SettingsSpec.model_validate(values)
        assert spec.path == ".codex/config.toml"
        assert spec.format is SettingsFormat.TOML
        assert spec.servers == "mcp_servers"
        assert spec.tool_list == "enabled_tools"

    def test_the_tool_list_is_read_by_its_field_name(self, values: Values) -> None:
        del values["tool-list"]
        values["tool_list"] = "enabled_tools"
        assert SettingsSpec.model_validate(values).tool_list == "enabled_tools"

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["servers"] = None
        values["tool-list"] = None
        spec = SettingsSpec.model_validate(values)
        assert spec.servers is None
        assert spec.tool_list is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("path", SESettingsSpecInvalidPath), ("format", SESettingsSpecInvalidFormat)],
    )
    def test_none_for_a_required_field_is_refused(
        self, values: Values, field: str, exception: Type[SEInvalidSettingsSpecException]
    ) -> None:
        values[field] = None
        with pytest.raises(exception):
            SettingsSpec.model_validate(values)

    @pytest.mark.parametrize("field", ["path", "format"])
    def test_a_missing_required_field_is_refused(self, values: Values, field: str) -> None:
        del values[field]
        with pytest.raises(ValidationError):
            SettingsSpec.model_validate(values)

    def test_the_strings_are_stripped(self) -> None:
        spec = SettingsSpec.model_validate(
            {"path": " .mcp.json ", "format": " json ", "servers": " mcpServers ", "tool-list": " tools "}
        )
        assert spec.path == ".mcp.json"
        assert spec.format is SettingsFormat.JSON
        assert spec.servers == "mcpServers"
        assert spec.tool_list == "tools"

    @pytest.mark.parametrize("value", [SettingsFormat.JSON, "json"])
    def test_the_format_is_read_from_a_member_or_its_value(
        self, values: Values, value: Union[SettingsFormat, str]
    ) -> None:
        values["format"] = value
        assert SettingsSpec.model_validate(values).format is SettingsFormat.JSON

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SESettingsSpecInvalidPath),
            ("path", "   ", SESettingsSpecInvalidPath),
            ("path", True, SESettingsSpecInvalidPath),
            ("path", 7, SESettingsSpecInvalidPath),
            ("format", "yaml", SESettingsSpecInvalidFormat),
            ("format", "JSON", SESettingsSpecInvalidFormat),
            ("format", "", SESettingsSpecInvalidFormat),
            ("format", 1, SESettingsSpecInvalidFormat),
            ("format", True, SESettingsSpecInvalidFormat),
            ("servers", "", SESettingsSpecInvalidServers),
            ("servers", "   ", SESettingsSpecInvalidServers),
            ("servers", 7, SESettingsSpecInvalidServers),
            ("servers", True, SESettingsSpecInvalidServers),
            ("tool-list", "", SESettingsSpecInvalidToolList),
            ("tool-list", "   ", SESettingsSpecInvalidToolList),
            ("tool-list", 7, SESettingsSpecInvalidToolList),
            ("tool-list", ["a"], SESettingsSpecInvalidToolList),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: JsonValue, exception: Type[SEInvalidSettingsSpecException]
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            SettingsSpec.model_validate(values)

    @pytest.mark.parametrize(
        "exception",
        [
            SESettingsSpecInvalidFormat,
            SESettingsSpecInvalidPath,
            SESettingsSpecInvalidServers,
            SESettingsSpecInvalidToolList,
        ],
    )
    def test_the_exceptions_are_invalid_model_exceptions(self, exception: Type[SEInvalidSettingsSpecException]) -> None:
        assert issubclass(exception, SEInvalidSettingsSpecException)
        assert issubclass(SEInvalidSettingsSpecException, SEInvalidModelException)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            SettingsSpec.model_validate(values)

    def test_a_spec_cannot_be_changed(self, values: Values) -> None:
        spec = SettingsSpec.model_validate(values)
        with pytest.raises(ValidationError):
            spec.path = "other.json"

    @pytest.mark.parametrize("by_alias", [True, False])
    def test_round_trip(self, values: Values, by_alias: bool) -> None:
        spec = SettingsSpec.model_validate(values)
        assert SettingsSpec.model_validate(spec.model_dump(mode="json", by_alias=by_alias)) == spec
