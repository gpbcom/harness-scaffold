from __future__ import annotations

# Standard library imports
from typing import Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.release.enums import ArtefactKind
from hscaffold.model.extension.pack.ci.step.step import CiStep
from hscaffold.model.extension.pack.release.artefact.artefact import ReleaseArtefact


class TestPythonRelease:
    def _config(self, release: Dict[str, JsonValue]) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python", "typescript"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                **release,
            }
        )

    def _package(self, name: str, pack: str, folder: str, **keys: str) -> Dict[str, JsonValue]:
        return {"name": name, "kind": "package", "pack": pack, "folder": folder, **keys}

    def test_release_version_writes_the_version_with_uv_in_each_folder_in_order(self) -> None:
        steps = PythonPack().release_version("1.2.0", [".", "packages/core"])
        assert steps == [
            CiStep(name="release-version", arguments=["uv", "version", "1.2.0"], working_folder="."),
            CiStep(name="release-version", arguments=["uv", "version", "1.2.0"], working_folder="packages/core"),
        ]

    def test_release_version_gives_nothing_for_no_folder(self) -> None:
        assert PythonPack().release_version("1.2.0", []) == []

    def test_release_artefacts_builds_and_publishes_only_the_python_package(self) -> None:
        config = self._config(
            {
                "release": {
                    "artefacts": [
                        self._package(
                            "core",
                            "python",
                            "packages/core",
                            **{"publish-to": "https://test.pypi.org/legacy/", "credential-key": "pypi-token-key"},
                        ),
                        self._package("web", "typescript", "packages/web"),
                        {"name": "server", "kind": "image", "image": "acme/server"},
                    ]
                }
            }
        )
        assert PythonPack().release_artefacts(config) == [
            ReleaseArtefact(
                name="core",
                kind=ArtefactKind.PACKAGE,
                build=["uv", "build", "--out-dir", "dist"],
                working_folder="packages/core",
                files=["dist/*.tar.gz", "dist/*.whl"],
                publish=["uv", "publish", "--publish-url", "https://test.pypi.org/legacy/"],
                publish_to="https://test.pypi.org/legacy/",
                credential_key="pypi-token-key",
            )
        ]

    def test_release_artefacts_does_not_publish_a_package_without_publish_to(self) -> None:
        config = self._config({"release": {"artefacts": [self._package("core", "python", "packages/core")]}})
        artefacts = PythonPack().release_artefacts(config)
        assert [artefact.publish for artefact in artefacts] == [[]]
        assert [artefact.publish_to for artefact in artefacts] == [None]

    def test_release_artefacts_keeps_the_order_of_the_python_packages(self) -> None:
        config = self._config(
            {
                "release": {
                    "artefacts": [
                        self._package("second", "python", "packages/second"),
                        self._package("first", "python", "packages/first"),
                    ]
                }
            }
        )
        artefacts = PythonPack().release_artefacts(config)
        assert [artefact.name for artefact in artefacts] == ["second", "first"]

    @pytest.mark.parametrize(
        "artefacts",
        [
            [],
            [{"name": "web", "kind": "package", "pack": "typescript", "folder": "packages/web"}],
            [{"name": "server", "kind": "image", "image": "acme/server"}],
        ],
    )
    def test_release_artefacts_gives_nothing_without_a_python_package(self, artefacts: List[JsonValue]) -> None:
        assert PythonPack().release_artefacts(self._config({"release": {"artefacts": artefacts}})) == []

    def test_release_artefacts_gives_nothing_without_a_release_section(self) -> None:
        assert PythonPack().release_artefacts(self._config({})) == []

    def test_two_calls_give_the_same_answer(self) -> None:
        config = self._config({"release": {"artefacts": [self._package("core", "python", "packages/core")]}})
        pack = PythonPack()
        assert pack.release_artefacts(config) == pack.release_artefacts(config)
        assert pack.release_version("1.2.0", ["."]) == pack.release_version("1.2.0", ["."])
