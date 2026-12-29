from __future__ import annotations

from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.module.board.release.artefact.exception import SEArtefactPackMissingError
from hscaffold.module.board.release.artefact.step.step import ArtefactSteps
from hscaffold.module.board.release.exception import SEReleaseVersionRefused
from tests.contract.language.pack.fake.pack import FakeLanguagePack
from tests.module.board.release.artefact.step.stand_in_pack import StandInPack


class TestArtefactSteps:
    IMAGE: Dict[str, JsonValue] = {"name": "app-image", "kind": "image", "image": "ghcr.io/acme/app", "folder": "."}
    BINARY: Dict[str, JsonValue] = {
        "name": "tool",
        "kind": "binary",
        "folder": "tools/cli",
        "command": "go build -o bin/tool ./cmd",
        "outputs": ["bin/tool"],
    }
    ARCHIVE: Dict[str, JsonValue] = {"name": "docs", "kind": "archive", "paths": ["docs"]}
    PACKAGE: Dict[str, JsonValue] = {"name": "core", "kind": "package", "pack": "fake", "folder": "packages/core"}

    def _config(self, artefacts: Optional[List[Dict[str, JsonValue]]] = None) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": [],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if artefacts is not None:
            data["release"] = {"artefacts": [*artefacts]}
        return HarnessConfig.model_validate(data)

    def test_an_image_is_built_with_buildx_and_tagged_with_the_version(self) -> None:
        image = dict(self.IMAGE, dockerfile="docker/Dockerfile", context=".")

        steps = ArtefactSteps().build_steps(self._config([image]), "1.2.0", [])

        assert steps == [
            CiStep(
                name="build-app-image",
                arguments=[
                    "docker",
                    "buildx",
                    "build",
                    "--file",
                    "docker/Dockerfile",
                    "--tag",
                    "ghcr.io/acme/app:1.2.0",
                    ".",
                ],
                working_folder=".",
            )
        ]

    def test_an_image_without_dockerfile_and_context_uses_the_defaults(self) -> None:
        steps = ArtefactSteps().build_steps(self._config([self.IMAGE]), "1.2.0", [])

        assert steps[0].arguments == [
            "docker",
            "buildx",
            "build",
            "--file",
            "Dockerfile",
            "--tag",
            "ghcr.io/acme/app:1.2.0",
            ".",
        ]

    def test_a_binary_runs_its_command_in_its_folder(self) -> None:
        steps = ArtefactSteps().build_steps(self._config([self.BINARY]), "1.2.0", [])

        assert steps == [
            CiStep(
                name="build-tool",
                arguments=["go", "build", "-o", "bin/tool", "./cmd"],
                working_folder="tools/cli",
            )
        ]

    def test_an_archive_gives_no_step(self) -> None:
        assert ArtefactSteps().steps(self._config([self.ARCHIVE]), "1.2.0", [StandInPack()]) == []

    def test_a_package_gives_the_version_step_of_its_pack(self) -> None:
        steps = ArtefactSteps().version_steps(self._config([self.PACKAGE]), "1.2.0", [StandInPack()])

        assert steps == [
            CiStep(name="release-version", arguments=["fake-version", "1.2.0"], working_folder="packages/core")
        ]

    def test_the_version_is_written_once_in_each_folder_of_a_pack_in_order(self) -> None:
        artefacts = [
            self.PACKAGE,
            dict(self.PACKAGE, name="api", folder="packages/api"),
            dict(self.PACKAGE, name="core-extra"),
        ]

        steps = ArtefactSteps().version_steps(self._config(artefacts), "1.2.0", [StandInPack()])

        assert [step.working_folder for step in steps] == ["packages/core", "packages/api"]

    def test_the_packages_of_another_pack_give_no_version_step(self) -> None:
        artefacts = [dict(self.PACKAGE, pack="other"), self.IMAGE]

        assert ArtefactSteps().version_steps(self._config(artefacts), "1.2.0", [StandInPack()]) == []

    def test_a_package_gives_the_build_step_of_its_pack_named_after_it(self) -> None:
        steps = ArtefactSteps().build_steps(self._config([self.PACKAGE]), "1.2.0", [StandInPack()])

        assert steps == [CiStep(name="build-core", arguments=["fake-build"], working_folder="packages/core")]

    def test_the_build_steps_follow_the_order_of_the_artefacts(self) -> None:
        config = self._config([self.BINARY, self.PACKAGE, self.ARCHIVE, self.IMAGE])

        steps = ArtefactSteps().build_steps(config, "1.2.0", [StandInPack()])

        assert [step.name for step in steps] == ["build-tool", "build-core", "build-app-image"]

    def test_the_steps_are_the_version_steps_then_the_build_steps(self) -> None:
        config = self._config([self.IMAGE, self.PACKAGE])
        artefact_steps = ArtefactSteps()

        steps = artefact_steps.steps(config, "1.2.0", [StandInPack()])

        assert [step.name for step in steps] == ["release-version", "build-app-image", "build-core"]
        assert steps == artefact_steps.version_steps(config, "1.2.0", [StandInPack()]) + artefact_steps.build_steps(
            config, "1.2.0", [StandInPack()]
        )

    @pytest.mark.parametrize("operation", ["version_steps", "build_steps", "steps"])
    def test_without_a_release_section_there_is_no_step(self, operation: str) -> None:
        assert getattr(ArtefactSteps(), operation)(self._config(), "1.2.0", [StandInPack()]) == []

    @pytest.mark.parametrize("operation", ["version_steps", "build_steps", "steps"])
    def test_a_version_that_is_not_three_numbers_is_refused(self, operation: str) -> None:
        config = self._config([self.PACKAGE])

        with pytest.raises(SEReleaseVersionRefused):
            getattr(ArtefactSteps(), operation)(config, "1.2", [StandInPack()])

    def test_a_package_whose_pack_is_not_given_is_refused(self) -> None:
        with pytest.raises(SEArtefactPackMissingError):
            ArtefactSteps().build_steps(self._config([self.PACKAGE]), "1.2.0", [])

    def test_a_package_whose_pack_returns_no_artefact_of_its_name_is_refused(self) -> None:
        with pytest.raises(SEArtefactPackMissingError):
            ArtefactSteps().build_steps(self._config([self.PACKAGE]), "1.2.0", [FakeLanguagePack()])

    def test_the_same_input_gives_the_same_steps(self) -> None:
        config = self._config([self.BINARY, self.PACKAGE, self.IMAGE])

        first = ArtefactSteps().steps(config, "1.2.0", [StandInPack()])
        second = ArtefactSteps().steps(config, "1.2.0", [StandInPack()])

        assert first == second
