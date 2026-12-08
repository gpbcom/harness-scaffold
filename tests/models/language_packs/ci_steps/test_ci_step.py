from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.models.language_packs.ci_steps.ci_step import CiStep
from hscaffold.models.language_packs.ci_steps.exceptions import (
    SECiStepInvalidArguments,
    SECiStepInvalidName,
    SECiStepInvalidToolVersions,
    SECiStepInvalidWorkingFolder,
)


class TestCiStep:
    def test_defaults(self) -> None:
        step = CiStep(name="lint", arguments=["fake-tool", "check"])

        assert step.name == "lint"
        assert step.arguments == ["fake-tool", "check"]
        assert step.tool_versions == {}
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
        assert step.tool_versions == {"fake-tool": "1.2"}
        assert step.working_folder == "sub/app"

    def test_none_becomes_the_default(self) -> None:
        step = CiStep.model_validate(
            {"name": "lint", "arguments": ["fake-tool"], "tool_versions": None, "working_folder": None}
        )

        assert step.tool_versions == {}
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

    def test_round_trip(self) -> None:
        step = CiStep(
            name="test", arguments=["fake-tool", "run"], tool_versions={"fake-tool": "1.2"}, working_folder="sub"
        )

        assert CiStep.model_validate(step.model_dump()) == step
        assert CiStep.model_validate_json(step.model_dump_json()) == step
