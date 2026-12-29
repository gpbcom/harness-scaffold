from __future__ import annotations

from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact


class TestTypeScriptRelease:
    VERSION = "1.2.0"
    REGISTRY = "https://registry.npmjs.org/"

    def _config(self, artefacts: Optional[List[JsonValue]]) -> HarnessConfig:
        data = {
            "project": {"name": "demo"},
            "languages": ["python", "typescript"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        if artefacts is not None:
            data["release"] = {"artefacts": artefacts}
        return HarnessConfig.model_validate(data)

    def _package(self, name: str, pack: str, folder: str, publish_to: Optional[str]) -> JsonValue:
        entry: Dict[str, JsonValue] = {"name": name, "kind": "package", "pack": pack, "folder": folder}
        if publish_to is not None:
            entry["publish-to"] = publish_to
            entry["credential-key"] = "npm-token"
        return entry

    def _artefact(self, name: str, folder: str, publish_to: Optional[str]) -> ReleaseArtefact:
        return ReleaseArtefact(
            name=name,
            kind=ArtefactKind.PACKAGE,
            build=["pnpm", "pack"],
            working_folder=folder,
            files=["*.tgz"],
            publish=["pnpm", "publish", "--registry", publish_to] if publish_to else [],
            publish_to=publish_to,
            credential_key="npm-token" if publish_to else None,
        )

    def test_the_version_is_written_in_each_folder_in_order(self) -> None:
        steps = TypeScriptPack().release_version(self.VERSION, ["packages/ui", "packages/api"])
        assert steps == [
            CiStep(
                name="release-version",
                arguments=["pnpm", "version", "1.2.0", "--no-git-tag-version"],
                working_folder=folder,
            )
            for folder in ["packages/ui", "packages/api"]
        ]

    def test_no_folder_gives_no_version_step(self) -> None:
        assert TypeScriptPack().release_version(self.VERSION, []) == []

    def test_only_the_typescript_package_is_built(self) -> None:
        config = self._config(
            [
                self._package("demo-lib", "python", "packages/lib", "https://upload.pypi.org/legacy/"),
                self._package("demo-ui", "typescript", "packages/ui", self.REGISTRY),
            ]
        )
        assert TypeScriptPack().release_artefacts(config) == [self._artefact("demo-ui", "packages/ui", self.REGISTRY)]

    def test_typescript_packages_keep_the_order_of_the_configuration(self) -> None:
        config = self._config(
            [
                self._package("demo-ui", "typescript", "packages/ui", self.REGISTRY),
                self._package("demo-api", "typescript", "packages/api", self.REGISTRY),
            ]
        )
        assert TypeScriptPack().release_artefacts(config) == [
            self._artefact("demo-ui", "packages/ui", self.REGISTRY),
            self._artefact("demo-api", "packages/api", self.REGISTRY),
        ]

    def test_an_artefact_of_another_kind_is_left_out(self) -> None:
        config = self._config([{"name": "demo-docs", "kind": "archive", "paths": ["docs"]}])
        assert TypeScriptPack().release_artefacts(config) == []

    def test_a_package_without_a_registry_is_not_published(self) -> None:
        config = self._config([self._package("demo-ui", "typescript", "packages/ui", None)])
        artefacts = TypeScriptPack().release_artefacts(config)
        assert artefacts == [self._artefact("demo-ui", "packages/ui", None)]
        assert artefacts[0].publish == []

    @pytest.mark.parametrize("artefacts", [None, []])
    def test_a_project_without_release_artefacts_gets_none(self, artefacts: Optional[List[JsonValue]]) -> None:
        assert TypeScriptPack().release_artefacts(self._config(artefacts)) == []

    def test_two_calls_give_the_same_answer(self) -> None:
        pack = TypeScriptPack()
        config = self._config([self._package("demo-ui", "typescript", "packages/ui", self.REGISTRY)])
        assert pack.release_artefacts(config) == pack.release_artefacts(config)
        assert pack.release_version(self.VERSION, ["packages/ui"]) == pack.release_version(
            self.VERSION, ["packages/ui"]
        )
