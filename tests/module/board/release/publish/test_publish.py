from __future__ import annotations

from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.module.board.release.artefact.record.enums import PublicationDecision
from hscaffold.module.board.release.artefact.exception import SEArtefactPackMissingError
from hscaffold.module.board.release.exception import SEReleaseVersionRefused
from hscaffold.module.board.release.publish.publish import ArtefactPublication
from tests.contract.language.pack.fake.pack import FakeLanguagePack
from tests.module.board.release.publish.publishing_pack import PublishingPack


class TestArtefactPublication:
    SHA256 = "0123456789abcdef" * 4
    PACKAGE: Dict[str, JsonValue] = {
        "name": "core",
        "kind": "package",
        "pack": "fake",
        "folder": "packages/core",
        "publish-to": "https://index.example.org",
        "credential-key": "pypi-token",
    }
    IMAGE: Dict[str, JsonValue] = {
        "name": "app-image",
        "kind": "image",
        "image": "acme/app",
        "registry": "ghcr.io",
        "folder": "docker",
        "publish-to": "ghcr.io",
        "credential-key": "registry-token",
    }
    BINARY: Dict[str, JsonValue] = {
        "name": "tool",
        "kind": "binary",
        "command": "go build -o bin/tool ./cmd",
        "outputs": ["bin/tool"],
        "publish-to": "dist-index",
        "credential-key": "binary-token",
    }
    ARCHIVE: Dict[str, JsonValue] = {
        "name": "docs",
        "kind": "archive",
        "paths": ["docs"],
        "publish-to": "dist-index",
    }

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

    def test_the_image_push_command_and_the_step_prefix(self) -> None:
        assert ArtefactPublication.IMAGE_PUSH == ("docker", "push")
        assert ArtefactPublication.PUBLISH_PREFIX == "publish-"

    def test_a_file_that_is_not_published_yet_is_published(self) -> None:
        assert ArtefactPublication().decide(self.SHA256, None) is PublicationDecision.PUBLISH

    @pytest.mark.parametrize(
        ("local", "remote"),
        [(SHA256, SHA256), (SHA256, SHA256.upper()), (SHA256.upper(), SHA256)],
        ids=["same-case", "remote-upper", "local-upper"],
    )
    def test_a_file_already_published_with_the_same_checksum_is_skipped(self, local: str, remote: str) -> None:
        assert ArtefactPublication().decide(local, remote) is PublicationDecision.SKIP

    def test_a_file_already_published_with_another_checksum_is_refused(self) -> None:
        assert ArtefactPublication().decide(self.SHA256, "0" * 64) is PublicationDecision.REFUSE

    @pytest.mark.parametrize(
        ("credential_key", "secret"),
        [
            ("pypi-token", "PYPI_TOKEN"),
            ("PYPI_TOKEN", "PYPI_TOKEN"),
            ("npm.token/eu 2", "NPM_TOKEN_EU_2"),
            ("cl\u00e9-token", "CL__TOKEN"),
        ],
    )
    def test_the_secret_name_is_the_credential_key_in_upper_case(self, credential_key: str, secret: str) -> None:
        assert ArtefactPublication().secret_name(credential_key) == secret

    def test_the_credential_keys_are_listed_once_each_in_the_order_of_the_artefacts(self) -> None:
        artefacts = [
            self.IMAGE,
            self.PACKAGE,
            dict(self.PACKAGE, name="api"),
            self.ARCHIVE,
            self.BINARY,
        ]

        assert ArtefactPublication().credential_keys(self._config(artefacts)) == [
            "registry-token",
            "pypi-token",
            "binary-token",
        ]

    def test_an_artefact_that_is_not_published_needs_no_credential_key(self) -> None:
        unpublished = {key: value for key, value in self.PACKAGE.items() if key != "publish-to"}

        assert ArtefactPublication().credential_keys(self._config([unpublished])) == []

    def test_without_a_release_section_there_is_no_credential_key(self) -> None:
        assert ArtefactPublication().credential_keys(self._config()) == []

    def test_a_package_runs_the_publish_command_of_its_pack_in_its_working_folder(self) -> None:
        steps = ArtefactPublication().publish_steps(self._config([self.PACKAGE]), "1.2.0", [PublishingPack()])

        assert steps == [
            CiStep(name="publish-core", arguments=["fake-publish", "core"], working_folder="packages/core/work")
        ]

    def test_an_image_is_pushed_to_its_registry_from_its_folder(self) -> None:
        steps = ArtefactPublication().publish_steps(self._config([self.IMAGE]), "1.2.0", [])

        assert steps == [
            CiStep(
                name="publish-app-image",
                arguments=["docker", "push", "ghcr.io/acme/app:1.2.0"],
                working_folder="docker",
            )
        ]

    def test_an_image_without_a_registry_is_pushed_by_its_name(self) -> None:
        image = {key: value for key, value in self.IMAGE.items() if key != "registry"}

        steps = ArtefactPublication().publish_steps(self._config([image]), "1.2.0", [])

        assert steps[0].arguments == ["docker", "push", "acme/app:1.2.0"]

    @pytest.mark.parametrize("artefact", [BINARY, ARCHIVE], ids=["binary", "archive"])
    def test_a_binary_or_an_archive_is_only_attached_so_it_has_no_step(self, artefact: Dict[str, JsonValue]) -> None:
        assert ArtefactPublication().publish_steps(self._config([artefact]), "1.2.0", []) == []

    @pytest.mark.parametrize("artefact", [PACKAGE, IMAGE], ids=["package", "image"])
    def test_an_artefact_without_publish_to_has_no_step(self, artefact: Dict[str, JsonValue]) -> None:
        unpublished = {key: value for key, value in artefact.items() if key != "publish-to"}

        steps = ArtefactPublication().publish_steps(self._config([unpublished]), "1.2.0", [PublishingPack()])

        assert steps == []

    def test_the_steps_follow_the_order_of_the_artefacts(self) -> None:
        config = self._config([self.IMAGE, self.BINARY, self.PACKAGE])

        steps = ArtefactPublication().publish_steps(config, "1.2.0", [PublishingPack()])

        assert [step.name for step in steps] == ["publish-app-image", "publish-core"]

    def test_without_a_release_section_there_is_no_step(self) -> None:
        assert ArtefactPublication().publish_steps(self._config(), "1.2.0", [PublishingPack()]) == []

    @pytest.mark.parametrize("version", ["1.2", "v1.2.0", "1.2.0-rc1", ""])
    def test_a_version_that_is_not_three_numbers_is_refused(self, version: str) -> None:
        config = self._config([self.PACKAGE])

        with pytest.raises(SEReleaseVersionRefused):
            ArtefactPublication().publish_steps(config, version, [PublishingPack()])

    @pytest.mark.parametrize("packs", [[], [FakeLanguagePack()]], ids=["no-pack", "no-artefact-of-its-name"])
    def test_a_package_that_no_pack_builds_is_refused(self, packs: List[FakeLanguagePack]) -> None:
        with pytest.raises(SEArtefactPackMissingError):
            ArtefactPublication().publish_steps(self._config([self.PACKAGE]), "1.2.0", packs)
