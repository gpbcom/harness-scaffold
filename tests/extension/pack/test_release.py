from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.exception import SELanguagePackCommandsRefusedError
from tests.contract.language.pack.fake.pack import FakeLanguagePack

PACKS: List[Type[LanguagePack]] = [PythonPack, TypeScriptPack]
OPERATIONS = ("release_version", "release_artefacts")


class TestReleaseOperations:
    def _config(self, language_id: str, with_release: bool) -> HarnessConfig:
        entry: Dict[str, JsonValue] = {"id": language_id}
        if with_release:
            entry["release"] = {"build": {"command": "make dist"}, "files": ["dist/*"]}
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": [entry],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    @pytest.mark.parametrize("operation", OPERATIONS)
    def test_a_release_operation_is_optional(self, operation: str) -> None:
        assert callable(getattr(LanguagePack, operation, None))
        assert operation not in LanguagePack.OPERATIONS
        assert operation not in LanguagePack.CONTRACT.operations
        assert operation not in LanguagePack.__abstractmethods__

    def test_the_interface_version_is_still_one(self) -> None:
        assert LanguagePack.INTERFACE_VERSION == "1"

    @pytest.mark.parametrize(
        ("version", "folders"),
        [("1.0.0", ["."]), ("2.3.4-rc.1", ["backend", "sdk"]), ("0.1.0", [])],
        ids=["root", "several-folders", "no-folder"],
    )
    def test_a_pack_that_overrides_nothing_has_no_version_step(self, version: str, folders: List[str]) -> None:
        assert FakeLanguagePack.release_version is LanguagePack.release_version
        assert FakeLanguagePack().release_version(version, folders) == []

    def test_a_pack_that_overrides_nothing_has_no_artefact(self) -> None:
        assert FakeLanguagePack.release_artefacts is LanguagePack.release_artefacts
        assert FakeLanguagePack().release_artefacts(self._config("fake", with_release=False)) == []

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_configured_refuses_a_release_key_for_a_pack_that_takes_no_commands(
        self, pack_class: Type[LanguagePack]
    ) -> None:
        pack = pack_class()
        pack_id = pack.describe().id
        config = self._config(pack_id, with_release=True)

        with pytest.raises(SELanguagePackCommandsRefusedError) as raised:
            pack.configured(config)

        assert pack_id in str(raised.value)

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_configured_returns_the_pack_itself_without_a_release_key(self, pack_class: Type[LanguagePack]) -> None:
        pack = pack_class()
        config = self._config(pack.describe().id, with_release=False)

        assert pack.configured(config) is pack

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_configured_ignores_the_release_key_of_another_pack(self, pack_class: Type[LanguagePack]) -> None:
        pack = pack_class()
        config = self._config("another-pack", with_release=True)

        assert pack.configured(config) is pack
