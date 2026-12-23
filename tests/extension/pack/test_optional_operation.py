from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.pack.exception import SELanguagePackCommandsRefusedError
from tests.contract.language.pack.fake.pack import FakeLanguagePack

PACKS: List[Type[LanguagePack]] = [FakeLanguagePack, PythonPack, TypeScriptPack]
OPTIONAL_OPERATIONS = ("code_models", "configured", "lacks", "propose_commands")


class TestOptionalOperation:
    def _config(self, language_id: str, with_commands: bool) -> HarnessConfig:
        entry: Dict[str, JsonValue] = {"id": language_id}
        if with_commands:
            entry["commands"] = {"lint": {"command": "go vet ./...", "working-folder": "."}}
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": [entry],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    def _snapshot(self, folder: Path) -> Dict[str, str]:
        return {
            str(path.relative_to(folder)): path.read_text(encoding="utf-8") if path.is_file() else ""
            for path in sorted(folder.rglob("*"))
        }

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_a_pack_takes_no_commands_by_default(self, pack_class: Type[LanguagePack]) -> None:
        assert pack_class.TAKES_COMMANDS is False

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_the_interface_version_is_still_one(self, pack_class: Type[LanguagePack]) -> None:
        assert pack_class.INTERFACE_VERSION == "1"
        assert LanguagePack.INTERFACE_VERSION == "1"

    @pytest.mark.parametrize("operation", OPTIONAL_OPERATIONS)
    def test_an_optional_operation_is_not_one_of_the_required_operations(self, operation: str) -> None:
        assert operation not in LanguagePack.OPERATIONS
        assert operation not in LanguagePack.CONTRACT.operations
        assert operation not in LanguagePack.__abstractmethods__

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_configured_returns_the_pack_itself_without_commands(self, pack_class: Type[LanguagePack]) -> None:
        pack = pack_class()
        config = self._config(pack.describe().id, with_commands=False)

        assert pack.configured(config) is pack

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_configured_returns_the_pack_itself_for_an_entry_of_another_pack(
        self, pack_class: Type[LanguagePack]
    ) -> None:
        pack = pack_class()
        config = self._config("another-pack", with_commands=True)

        assert pack.configured(config) is pack

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_configured_refuses_commands_for_a_pack_that_takes_none(self, pack_class: Type[LanguagePack]) -> None:
        pack = pack_class()
        pack_id = pack.describe().id
        config = self._config(pack_id, with_commands=True)

        with pytest.raises(SELanguagePackCommandsRefusedError) as raised:
            pack.configured(config)

        assert pack_id in str(raised.value)
        assert raised.value.EXIT_CODE == ExitCode.USAGE

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_lacks_is_empty_by_default(self, pack_class: Type[LanguagePack]) -> None:
        assert pack_class().lacks() == []

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_propose_commands_is_empty_by_default(self, pack_class: Type[LanguagePack], tmp_path: Path) -> None:
        assert pack_class().propose_commands(tmp_path) == []

    @pytest.mark.parametrize("pack_class", PACKS, ids=[pack.__name__ for pack in PACKS])
    def test_propose_commands_leaves_the_folder_as_it_was(self, pack_class: Type[LanguagePack], tmp_path: Path) -> None:
        (tmp_path / "pyproject.toml").write_text("[project]\nname = 'demo'\n", encoding="utf-8")
        (tmp_path / "package.json").write_text('{"scripts": {"lint": "eslint ."}}\n', encoding="utf-8")
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "main.py").write_text("print('hello')\n", encoding="utf-8")
        before = self._snapshot(tmp_path)

        pack_class().propose_commands(tmp_path)

        assert self._snapshot(tmp_path) == before

    @pytest.mark.parametrize("pack_class", [GenericPack, TypeScriptPack], ids=["GenericPack", "TypeScriptPack"])
    def test_code_models_is_empty_for_a_pack_that_does_not_override_it(self, pack_class: Type[LanguagePack]) -> None:
        assert pack_class().code_models("src/app.py", "class A(BaseModel):\n    a: int\n") == []

    def test_code_models_is_not_overridden_by_the_generic_and_typescript_packs(self) -> None:
        assert GenericPack.code_models is LanguagePack.code_models
        assert TypeScriptPack.code_models is LanguagePack.code_models
