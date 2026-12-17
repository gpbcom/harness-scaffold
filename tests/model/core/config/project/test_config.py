from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigInvalidSection,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
)
from hscaffold.model.core.config.project.config import ProjectConfig
from hscaffold.model.core.config.project.exception import (
    SEInvalidProjectConfigException,
    SEProjectConfigInvalidDescription,
    SEProjectConfigInvalidName,
)


class TestProjectConfig:
    def test_defaults(self) -> None:
        config = ProjectConfig(name="demo")
        assert config.name == "demo"
        assert config.description is None
        assert ProjectConfig.SECTION == "project"
        assert (ProjectConfig.NAME_MIN, ProjectConfig.NAME_MAX, ProjectConfig.DESCRIPTION_MAX) == (1, 100, 200)

    def test_full_valid_construction(self) -> None:
        config = ProjectConfig(name="  My project  ", description="  A short description.  ")
        assert config.name == "My project"
        assert config.description == "A short description."

    def test_none_becomes_the_default(self) -> None:
        assert ProjectConfig(name="demo", description=None).description is None

    @pytest.mark.parametrize("name", ["a", "x" * 100, "My project"])
    def test_a_good_name_is_accepted(self, name: str) -> None:
        assert ProjectConfig(name=name).name == name

    @pytest.mark.parametrize("description", ["a", "x" * 200, "One line, with punctuation."])
    def test_a_good_description_is_accepted(self, description: str) -> None:
        assert ProjectConfig(name="demo", description=description).description == description

    @pytest.mark.parametrize("name", [True, False, 5, 1.5, ["demo"], "", "   ", "x" * 101])
    def test_rejects_bad_names(self, name: JsonValue) -> None:
        with pytest.raises(SEProjectConfigInvalidName) as raised:
            ProjectConfig.model_validate({"name": name})
        assert "project.name" in raised.value.cause

    @pytest.mark.parametrize(
        "description",
        [True, False, 5, 1.5, ["text"], "", "   ", "a\nb", "a\r\nb", "x" * 201],
    )
    def test_rejects_bad_values(self, description: JsonValue) -> None:
        with pytest.raises(SEProjectConfigInvalidDescription) as raised:
            ProjectConfig.model_validate({"name": "demo", "description": description})
        assert "project.description" in raised.value.cause

    def test_a_bad_value_is_an_invalid_project_config_exception(self) -> None:
        with pytest.raises(SEInvalidProjectConfigException):
            ProjectConfig(name="")

    def test_rejects_unknown_keys(self) -> None:
        data: Dict[str, JsonValue] = {"name": "demo", "colour": "red"}
        with pytest.raises(SEHarnessConfigUnknownKey) as raised:
            ProjectConfig.model_validate(data)
        assert "project.colour" in raised.value.cause
        assert "name, description" in raised.value.action

    def test_a_missing_name_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigMissingKey) as raised:
            ProjectConfig.model_validate({"description": "text"})
        assert "project.name" in raised.value.cause

    def test_a_section_that_is_a_str_is_refused(self) -> None:
        with pytest.raises(SEHarnessConfigInvalidSection):
            ProjectConfig.model_validate("demo")

    def test_round_trip(self) -> None:
        config = ProjectConfig(name="demo", description="Text.")
        assert ProjectConfig.model_validate(config.model_dump()) == config
