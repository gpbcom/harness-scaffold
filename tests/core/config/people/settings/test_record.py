from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.people.settings.exception import SEPersonalSettingsInvalid
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile


class TestPersonalSettingsFileMethod:
    WORKFLOW: ClassVar[str] = "my-pack"
    OVERRIDES_DIR: ClassVar[str] = "~/.hscaffold/method"
    RULES: ClassVar[List[str]] = ["~/rules/ANA-1.yaml"]
    CONTENT: ClassVar[str] = (
        "method:\n  workflow: my-pack\n  overrides-dir: ~/.hscaffold/method\n  rules:\n    - ~/rules/ANA-1.yaml\n"
    )

    @staticmethod
    def a_file(home: Path, content: str) -> PersonalSettingsFile:
        settings_file = PersonalSettingsFile(home=home, environment={}, platform="linux")
        settings_file.path().parent.mkdir(parents=True, exist_ok=True)
        settings_file.path().write_text(content, encoding="utf-8")
        return settings_file

    @staticmethod
    def a_method_section(settings_file: PersonalSettingsFile) -> Dict[str, JsonValue]:
        document = yaml.safe_load(settings_file.path().read_text(encoding="utf-8"))
        return document.get("method", {})

    def test_the_method_section_is_read_into_the_settings(self, tmp_path: Path) -> None:
        method = self.a_file(tmp_path, self.CONTENT).read().method
        assert method.workflow == self.WORKFLOW
        assert method.overrides_dir == self.OVERRIDES_DIR
        assert method.rules == self.RULES

    def test_an_unknown_key_under_method_is_refused_naming_the_file_and_the_key(self, tmp_path: Path) -> None:
        settings_file = self.a_file(tmp_path, "method:\n  colour: red\n")
        with pytest.raises(SEPersonalSettingsInvalid) as error:
            settings_file.read()
        assert str(settings_file.path()) in error.value.cause
        assert "method.colour" in error.value.cause

    @pytest.mark.parametrize("team", ["", "team:\n  me: bob\n"])
    def test_recording_the_person_keeps_the_method_section(self, tmp_path: Path, team: str) -> None:
        settings_file = self.a_file(tmp_path, team + self.CONTENT)
        assert settings_file.record_me("ana") is True
        settings = settings_file.read()
        assert settings.team.me == "ana"
        assert settings.method.workflow == self.WORKFLOW
        assert settings.method.overrides_dir == self.OVERRIDES_DIR
        assert settings.method.rules == self.RULES
        assert self.a_method_section(settings_file) == {
            "workflow": self.WORKFLOW,
            "overrides-dir": self.OVERRIDES_DIR,
            "rules": self.RULES,
        }

    @pytest.mark.parametrize(("second_id", "written"), [("ana", False), ("bob", True)])
    def test_a_second_recording_keeps_the_method_section(self, tmp_path: Path, second_id: str, written: bool) -> None:
        settings_file = self.a_file(tmp_path, self.CONTENT)
        settings_file.record_me("ana")
        method = settings_file.read().method
        assert settings_file.record_me(second_id) is written
        settings = settings_file.read()
        assert settings.team.me == second_id
        assert settings.method == method
        assert settings.method.workflow == self.WORKFLOW

    def test_recording_without_a_method_section_writes_no_method_value_but_the_defaults(self, tmp_path: Path) -> None:
        settings_file = PersonalSettingsFile(home=tmp_path, environment={}, platform="linux")
        assert settings_file.record_me("ana") is True
        assert all(value in (None, []) for value in self.a_method_section(settings_file).values())
        method = settings_file.read().method
        assert method.workflow is None
        assert method.overrides_dir is None
        assert method.rules == []
