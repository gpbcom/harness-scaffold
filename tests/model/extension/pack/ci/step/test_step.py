from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.extension.pack.ci.step.exception import (
    SECiStepInvalidArguments,
    SECiStepInvalidName,
    SECiStepInvalidToolVersions,
    SECiStepInvalidWorkingFolder,
)
from hscaffold.model.extension.pack.ci.step.step import CiStep


class TestCiStep:
    def test_defaults(self) -> None:
        step = CiStep(name="lint", arguments=["fake-tool", "check"])

        assert step.name == "lint"
        assert step.arguments == ["fake-tool", "check"]
        assert step.tool_versions == []
        assert step.working_folder == "."

    def test_full_valid_construction(self) -> None:
        step = CiStep.model_validate(
            {
                "name": "  test  ",
                "arguments": (" fake-tool ", " run "),
                "tool_versions": {" fake-tool ": " 1.2 "},
                "working_folder": " sub/app ",
            }
        )

        assert step.name == "test"
        assert step.arguments == ["fake-tool", "run"]
        assert step.tool_versions == [TextEntry(key="fake-tool", value="1.2")]
        assert step.working_folder == "sub/app"

    def test_none_becomes_the_default(self) -> None:
        step = CiStep.model_validate(
            {"name": "lint", "arguments": ["fake-tool"], "tool_versions": None, "working_folder": None}
        )

        assert step.tool_versions == []
        assert step.working_folder == "."

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SECiStepInvalidName),
            ("name", "   ", SECiStepInvalidName),
            ("name", 5, SECiStepInvalidName),
            ("name", True, SECiStepInvalidName),
            ("name", None, SECiStepInvalidName),
            ("arguments", [], SECiStepInvalidArguments),
            ("arguments", "fake-tool check", SECiStepInvalidArguments),
            ("arguments", ["fake-tool", ""], SECiStepInvalidArguments),
            ("arguments", ["fake-tool", 5], SECiStepInvalidArguments),
            ("arguments", ["fake-tool", True], SECiStepInvalidArguments),
            ("arguments", 5, SECiStepInvalidArguments),
            ("arguments", None, SECiStepInvalidArguments),
            ("tool_versions", {"": "1.2"}, SECiStepInvalidToolVersions),
            ("tool_versions", {"fake-tool": ""}, SECiStepInvalidToolVersions),
            ("tool_versions", {"fake-tool": "  "}, SECiStepInvalidToolVersions),
            ("tool_versions", {"fake-tool": 5}, SECiStepInvalidToolVersions),
            ("tool_versions", {"fake-tool": True}, SECiStepInvalidToolVersions),
            ("tool_versions", ["fake-tool"], SECiStepInvalidToolVersions),
            ("tool_versions", 5, SECiStepInvalidToolVersions),
            ("tool_versions", "fake-tool", SECiStepInvalidToolVersions),
            ("tool_versions", [5], SECiStepInvalidToolVersions),
            ("tool_versions", [TextEntry(key="fake-tool", value="  ")], SECiStepInvalidToolVersions),
            (
                "tool_versions",
                [TextEntry(key="fake-tool", value="1"), TextEntry(key="fake-tool", value="2")],
                SECiStepInvalidToolVersions,
            ),
            (
                "tool_versions",
                [{"key": "fake-tool", "value": "1"}, {"key": "fake-tool", "value": "2"}],
                SECiStepInvalidToolVersions,
            ),
            ("working_folder", "", SECiStepInvalidWorkingFolder),
            ("working_folder", "/absolute", SECiStepInvalidWorkingFolder),
            ("working_folder", "../outside", SECiStepInvalidWorkingFolder),
            ("working_folder", 5, SECiStepInvalidWorkingFolder),
            ("working_folder", True, SECiStepInvalidWorkingFolder),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"name": "lint", "arguments": ["fake-tool"]}
        data[field] = value

        with pytest.raises(exception):
            CiStep.model_validate(data)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CiStep.model_validate({"name": "lint", "arguments": ["fake-tool"], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        step = CiStep(name="lint", arguments=["fake-tool"])

        with pytest.raises(ValidationError):
            step.name = "test"

    @pytest.mark.parametrize(
        "tool_versions",
        [
            [TextEntry(key="fake-tool", value="1.2"), TextEntry(key="other-tool", value="3")],
            [{"key": "fake-tool", "value": "1.2"}, {"key": "other-tool", "value": "3"}],
        ],
    )
    def test_tool_versions_are_read_from_entries(self, tool_versions: JsonValue) -> None:
        step = CiStep.model_validate({"name": "lint", "arguments": ["fake-tool"], "tool_versions": tool_versions})

        assert step.tool_versions == [
            TextEntry(key="fake-tool", value="1.2"),
            TextEntry(key="other-tool", value="3"),
        ]

    def test_the_tool_versions_of_today_are_read_and_dumped_back(self) -> None:
        data: Dict[str, JsonValue] = {
            "name": "test",
            "arguments": ["fake-tool", "run"],
            "tool_versions": {"zig": "0.13", "fake-tool": "1.2"},
            "working_folder": "sub",
        }

        step = CiStep.model_validate(data)

        assert step.tool_versions == [TextEntry(key="zig", value="0.13"), TextEntry(key="fake-tool", value="1.2")]
        assert json.dumps(step.model_dump()) == json.dumps(data)
        assert json.dumps(step.model_dump(mode="json", by_alias=True)) == json.dumps(data)
        assert step.model_dump_json() == json.dumps(data, separators=(",", ":"))

    def test_round_trip(self) -> None:
        step = CiStep(
            name="test",
            arguments=["fake-tool", "run"],
            tool_versions=[TextEntry(key="fake-tool", value="1.2")],
            working_folder="sub",
        )

        assert CiStep.model_validate(step.model_dump()) == step
        assert CiStep.model_validate_json(step.model_dump_json()) == step
