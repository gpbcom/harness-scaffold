from __future__ import annotations

from typing import Dict, List, Optional, Union

import pytest
from pydantic import JsonValue

from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact


class TestGenericRelease:
    VERSION: Dict[str, JsonValue] = {"command": "mvn versions:set -DnewVersion={version}", "working-folder": "app"}
    BUILD: Dict[str, JsonValue] = {"command": "mvn package", "working-folder": "app"}
    PUBLISH: Dict[str, JsonValue] = {"command": "mvn deploy", "working-folder": "app"}
    RELEASE: Dict[str, JsonValue] = {"version": VERSION, "build": BUILD, "files": ["target/*.jar"], "publish": PUBLISH}
    JAR: Dict[str, JsonValue] = {"name": "jar", "kind": "package", "pack": "generic"}

    def _entry(self, release: Optional[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
        if release is None:
            return {"id": "generic"}
        return {"id": "generic", "release": release}

    def _config(
        self,
        entry: Union[str, Dict[str, JsonValue]],
        artefacts: Optional[List[JsonValue]] = None,
    ) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": [entry],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if artefacts is not None:
            data["release"] = {"artefacts": artefacts}
        return HarnessConfig.model_validate(data)

    def _jar(self, publish: List[str]) -> ReleaseArtefact:
        return ReleaseArtefact(
            name="jar",
            kind=ArtefactKind.PACKAGE,
            build=["mvn", "package"],
            working_folder="app",
            files=["target/*.jar"],
            publish=publish,
        )

    def test_a_configured_pack_takes_the_release_commands_of_its_entry(self) -> None:
        pack = GenericPack().configured(self._config(self._entry(self.RELEASE), [self.JAR]))
        assert isinstance(pack, GenericPack)
        assert pack.declared is not None
        assert pack.declared.release is not None

    def test_the_version_is_written_by_the_entry_command_in_its_working_folder(self) -> None:
        pack = GenericPack().configured(self._config(self._entry(self.RELEASE), [self.JAR]))
        assert pack.release_version("1.2.0", ["."]) == [
            CiStep(
                name="release-version",
                arguments=["mvn", "versions:set", "-DnewVersion=1.2.0"],
                working_folder="app",
            )
        ]

    def test_the_folders_do_not_change_where_the_version_is_written(self) -> None:
        pack = GenericPack().configured(self._config(self._entry(self.RELEASE), [self.JAR]))
        assert pack.release_version("1.2.0", ["other", "more"]) == pack.release_version("1.2.0", ["."])

    def test_the_package_is_built_and_published_by_the_entry_commands(self) -> None:
        config = self._config(self._entry(self.RELEASE), [self.JAR])
        assert GenericPack().configured(config).release_artefacts(config) == [self._jar(["mvn", "deploy"])]

    def test_an_entry_without_a_publish_command_publishes_nothing(self) -> None:
        config = self._config(self._entry({"build": self.BUILD, "files": ["target/*.jar"]}), [self.JAR])
        assert GenericPack().configured(config).release_artefacts(config) == [self._jar([])]

    def test_the_publication_target_and_credential_name_of_the_artefact_are_carried(self) -> None:
        artefact = {**self.JAR, "publish-to": "https://repo.example.org/maven", "credential-key": "maven-token-key"}
        config = self._config(self._entry(self.RELEASE), [artefact])
        [built] = GenericPack().configured(config).release_artefacts(config)
        assert built.publish_to == "https://repo.example.org/maven"
        assert built.credential_key == "maven-token-key"

    def test_only_the_generic_packages_are_built_in_the_order_declared(self) -> None:
        config = self._config(
            self._entry(self.RELEASE),
            [
                {"name": "second", "kind": "package", "pack": "generic"},
                {"name": "wheel", "kind": "package", "pack": "python"},
                {"name": "container", "kind": "image", "image": "demo"},
                {"name": "first", "kind": "package", "pack": "generic"},
            ],
        )
        artefacts = GenericPack().configured(config).release_artefacts(config)
        assert [artefact.name for artefact in artefacts] == ["second", "first"]

    def test_a_configuration_without_a_release_section_builds_no_package(self) -> None:
        config = self._config(self._entry(self.RELEASE))
        assert GenericPack().configured(config).release_artefacts(config) == []

    @pytest.mark.parametrize("entry", ["generic", {"id": "generic"}])
    def test_an_entry_without_a_release_writes_no_version_and_builds_no_package(
        self, entry: Union[str, Dict[str, JsonValue]]
    ) -> None:
        config = self._config(entry, [self.JAR])
        pack = GenericPack().configured(config)
        assert pack.release_version("1.2.0", ["."]) == []
        assert pack.release_artefacts(config) == []

    def test_a_pack_without_an_entry_writes_no_version(self) -> None:
        assert GenericPack().release_version("1.2.0", ["."]) == []

    def test_a_release_without_a_version_command_writes_no_version(self) -> None:
        config = self._config(self._entry({"build": self.BUILD, "files": ["target/*.jar"]}), [self.JAR])
        assert GenericPack().configured(config).release_version("1.2.0", ["."]) == []

    def test_a_release_without_a_build_command_builds_no_package(self) -> None:
        config = self._config(self._entry({"version": self.VERSION}), [self.JAR])
        assert GenericPack().configured(config).release_artefacts(config) == []

    def test_a_release_key_changes_neither_the_commands_nor_what_the_pack_lacks(self) -> None:
        commands: Dict[str, JsonValue] = {"test": {"command": "mvn test", "working-folder": "app"}}
        plain = GenericPack().configured(self._config({"id": "generic", "commands": commands}))
        released = GenericPack().configured(
            self._config({"id": "generic", "commands": commands, "release": self.RELEASE})
        )
        assert released.commands("default") == plain.commands("default")
        assert released.lacks() == plain.lacks()
        assert [command.name for command in released.commands("default")] == ["test"]
