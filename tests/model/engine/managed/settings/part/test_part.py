from __future__ import annotations

from typing import Dict, List, Type

import pytest
from pydantic import JsonValue, ValidationError

from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.settings.part.exception import (
    SEInvalidSettingsPartException,
    SESettingsPartInvalidData,
    SESettingsPartInvalidPath,
)
from hscaffold.model.engine.managed.settings.part.part import SettingsPart

Values = Dict[str, JsonValue]


class TestSettingsPart:
    @pytest.fixture
    def values(self) -> Values:
        return {"path": ".mcp.json", "data": {"mcpServers": {"harness": {"command": "uvx", "args": ["a"]}}}}

    def test_defaults(self) -> None:
        part = SettingsPart.model_validate({"path": ".mcp.json"})
        assert part.data == []
        assert SettingsPart.model_fields["path"].is_required()

    def test_full_valid_construction(self, values: Values) -> None:
        part = SettingsPart.model_validate(values)
        assert part.path == ".mcp.json"
        assert part.data == [
            JsonEntry(key="mcpServers", value={"harness": {"command": "uvx", "args": ["a"]}}),
        ]

    def test_none_becomes_the_default(self, values: Values) -> None:
        values["data"] = None
        assert SettingsPart.model_validate(values).data == []

    def test_a_mapping_is_read_into_entries_in_its_order_and_written_back(self) -> None:
        mapping = {"zulu": 1, "alpha": {"nested": [True, None]}}

        part = SettingsPart.model_validate({"path": ".mcp.json", "data": mapping})

        assert part.data == [JsonEntry(key="zulu", value=1), JsonEntry(key="alpha", value={"nested": [True, None]})]
        assert list(part.model_dump()["data"].items()) == list(mapping.items())
        assert list(part.model_dump(mode="json")["data"].items()) == list(mapping.items())

    @pytest.mark.parametrize(
        "entries",
        [[JsonEntry(key="model", value="a")], [{"key": "model", "value": "a"}]],
        ids=["entries", "mappings"],
    )
    def test_a_list_of_entries_is_accepted(self, entries: List[JsonValue]) -> None:
        part = SettingsPart.model_validate({"path": ".mcp.json", "data": entries})

        assert part.data == [JsonEntry(key="model", value="a")]

    def test_the_value_of_a_present_key_is_given(self, values: Values) -> None:
        part = SettingsPart.model_validate(values)

        assert part.value("mcpServers") == {"harness": {"command": "uvx", "args": ["a"]}}

    def test_the_value_of_an_absent_key_is_none(self, values: Values) -> None:
        assert SettingsPart.model_validate(values).value("model") is None

    def test_none_for_the_path_is_refused(self, values: Values) -> None:
        values["path"] = None
        with pytest.raises(SESettingsPartInvalidPath):
            SettingsPart.model_validate(values)

    def test_a_missing_path_is_refused(self) -> None:
        with pytest.raises(ValidationError):
            SettingsPart.model_validate({})

    @pytest.mark.parametrize(
        ("written", "read"),
        [
            ("  .codex/config.toml ", ".codex/config.toml"),
            (".codex\\config.toml", ".codex/config.toml"),
            (".grok\\config.toml", ".grok/config.toml"),
        ],
    )
    def test_the_path_is_stripped_and_a_backslash_read_as_a_slash(
        self, values: Values, written: str, read: str
    ) -> None:
        values["path"] = written
        assert SettingsPart.model_validate(values).path == read

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SESettingsPartInvalidPath),
            ("path", "   ", SESettingsPartInvalidPath),
            ("path", "/etc/x", SESettingsPartInvalidPath),
            ("path", True, SESettingsPartInvalidPath),
            ("path", 7, SESettingsPartInvalidPath),
            ("data", "a", SESettingsPartInvalidData),
            ("data", ["a"], SESettingsPartInvalidData),
            ("data", 7, SESettingsPartInvalidData),
            ("data", True, SESettingsPartInvalidData),
            ("data", {1: "a"}, SESettingsPartInvalidData),
            ("data", [{"key": "a", "value": 1}, {"key": "a", "value": 2}], SESettingsPartInvalidData),
        ],
    )
    def test_rejects_bad_values(
        self, values: Values, field: str, value: JsonValue, exception: Type[SEInvalidSettingsPartException]
    ) -> None:
        values[field] = value
        with pytest.raises(exception):
            SettingsPart.model_validate(values)

    @pytest.mark.parametrize("exception", [SESettingsPartInvalidData, SESettingsPartInvalidPath])
    def test_the_exceptions_are_invalid_model_exceptions(self, exception: Type[SEInvalidSettingsPartException]) -> None:
        assert issubclass(exception, SEInvalidSettingsPartException)
        assert issubclass(SEInvalidSettingsPartException, SEInvalidModelException)

    def test_rejects_unknown_keys(self, values: Values) -> None:
        values["colour"] = "red"
        with pytest.raises(ValidationError):
            SettingsPart.model_validate(values)

    def test_a_part_cannot_be_changed(self, values: Values) -> None:
        part = SettingsPart.model_validate(values)
        with pytest.raises(ValidationError):
            part.path = "other.json"

    def test_round_trip(self, values: Values) -> None:
        part = SettingsPart.model_validate(values)
        assert SettingsPart.model_validate(part.model_dump(mode="json")) == part
