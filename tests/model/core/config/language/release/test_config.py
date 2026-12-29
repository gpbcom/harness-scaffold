from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.harness.config.exception import SEHarnessConfigUnknownKey
from hscaffold.model.core.config.language.command.config import LanguageCommandConfig
from hscaffold.model.core.config.language.command.exception import SELanguageCommandConfigInvalidCommand
from hscaffold.model.core.config.language.release.config import LanguageReleaseConfig
from hscaffold.model.core.config.language.release.exception import (
    SEInvalidLanguageReleaseConfigException,
    SELanguageReleaseConfigInvalidFiles,
    SELanguageReleaseConfigInvalidPublish,
)


class TestLanguageReleaseConfig:
    BUILD: Dict[str, str] = {"command": "mvn package"}

    def test_defaults(self) -> None:
        config = LanguageReleaseConfig()

        assert config.version is None
        assert config.build is None
        assert config.files == []
        assert config.publish is None
        assert LanguageReleaseConfig.SECTION == "languages.release"
        assert LanguageReleaseConfig.VERSION_PLACEHOLDER == "{version}"

    def test_full_valid_construction(self) -> None:
        config = LanguageReleaseConfig.model_validate(
            {
                "version": {"command": "mvn versions:set -DnewVersion={version}"},
                "build": {"command": "mvn package", "working-folder": "services/api"},
                "files": ["target/*.jar", "target/**/*.pom"],
                "publish": {"command": "mvn deploy"},
            }
        )

        assert config.version == LanguageCommandConfig(command="mvn versions:set -DnewVersion={version}")
        assert config.build == LanguageCommandConfig(command="mvn package", working_folder="services/api")
        assert config.files == ["target/*.jar", "target/**/*.pom"]
        assert config.publish == LanguageCommandConfig(command="mvn deploy")

    def test_none_becomes_the_default(self) -> None:
        config = LanguageReleaseConfig.model_validate({"version": None, "build": None, "files": None, "publish": None})

        assert config == LanguageReleaseConfig()
        assert config.files == []

    @pytest.mark.parametrize(
        "files",
        [
            "dist/*",
            5,
            True,
            {"dist": "*"},
            [""],
            ["   "],
            [5],
            [None],
            ["dist/*", ""],
            ["dist\\*"],
            [".."],
            ["../x"],
            ["dist/../x"],
            ["/x"],
            ["~/x"],
            ["C:/x"],
            ["c:x"],
        ],
    )
    def test_rejects_bad_values(self, files: JsonValue) -> None:
        with pytest.raises(SELanguageReleaseConfigInvalidFiles):
            LanguageReleaseConfig.model_validate({"build": self.BUILD, "files": files})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(SEHarnessConfigUnknownKey) as caught:
            LanguageReleaseConfig.model_validate({"colour": "red"})

        assert "languages.release.colour" in caught.value.cause
        assert "version, build, files, publish" in caught.value.action

    def test_round_trip(self) -> None:
        config = LanguageReleaseConfig.model_validate(
            {"build": self.BUILD, "files": ["target/*.jar"], "publish": {"command": "mvn deploy"}}
        )

        assert LanguageReleaseConfig.model_validate(config) == config
        assert LanguageReleaseConfig.model_validate(config.model_dump(mode="json", exclude_none=True)) == config

    @pytest.mark.parametrize(
        ("data", "error_type"),
        [
            ({"build": {"command": "mvn package"}}, SELanguageReleaseConfigInvalidFiles),
            ({"build": {"command": "mvn package"}, "files": []}, SELanguageReleaseConfigInvalidFiles),
            ({"files": ["target/*.jar"]}, SELanguageReleaseConfigInvalidFiles),
            ({"publish": {"command": "mvn deploy"}}, SELanguageReleaseConfigInvalidPublish),
        ],
    )
    def test_keys_that_need_one_another_are_refused_apart(
        self,
        data: Dict[str, JsonValue],
        error_type: Type[SEInvalidLanguageReleaseConfigException],
    ) -> None:
        with pytest.raises(error_type):
            LanguageReleaseConfig.model_validate(data)

    @pytest.mark.parametrize("key", ["version", "build", "publish"])
    def test_a_shell_operator_in_a_command_is_refused(self, key: str) -> None:
        with pytest.raises(SELanguageCommandConfigInvalidCommand):
            LanguageReleaseConfig.model_validate({key: {"command": "mvn package && mvn deploy"}})

    @pytest.mark.parametrize(
        ("command", "arguments"),
        [
            ("mvn versions:set -DnewVersion={version}", ["mvn", "versions:set", "-DnewVersion=1.2.0"]),
            ("bump {version} --tag=v{version}", ["bump", "1.2.0", "--tag=v1.2.0"]),
            ("bump '{version}' {version}-{version}", ["bump", "1.2.0", "1.2.0-1.2.0"]),
            ("bump --next", ["bump", "--next"]),
        ],
    )
    def test_the_version_arguments_hold_the_version_in_place_of_each_placeholder(
        self, command: str, arguments: List[str]
    ) -> None:
        config = LanguageReleaseConfig.model_validate({"version": {"command": command}})

        assert config.version_arguments("1.2.0") == arguments

    def test_the_version_arguments_without_a_version_command_are_empty(self) -> None:
        assert LanguageReleaseConfig().version_arguments("1.2.0") == []
