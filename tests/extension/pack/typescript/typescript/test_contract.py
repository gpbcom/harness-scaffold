from __future__ import annotations

import ast
from pathlib import Path
from typing import List

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.language.pack.contract import LanguagePackContract


class TestTypeScriptPackContract:
    contract = LanguagePackContract()

    def _config(self) -> HarnessConfig:
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["typescript"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _folder(self, tmp_path: Path) -> Path:
        folder = tmp_path / "project"
        folder.mkdir()
        return folder

    def test_every_operation_is_present_callable_and_not_abstract(self) -> None:
        self.contract.check_operations(TypeScriptPack)

    def test_the_interface_version_is_one_the_contract_accepts(self) -> None:
        self.contract.check_interface_version(TypeScriptPack())

    def test_every_operation_returns_its_model(self, tmp_path: Path) -> None:
        self.contract.check_return_models(TypeScriptPack(), self._config(), self._folder(tmp_path))

    def test_the_skeleton_stays_inside_the_folders_and_writes_nothing(self, tmp_path: Path) -> None:
        self.contract.check_skeleton(TypeScriptPack(), self._config(), ["app", "lib"], self._folder(tmp_path))

    def test_each_toolchain_holds_the_commands_and_an_undeclared_one_is_refused(self, tmp_path: Path) -> None:
        self.contract.check_commands(TypeScriptPack(), self._folder(tmp_path))

    def test_two_calls_on_the_same_input_give_equal_answers(self, tmp_path: Path) -> None:
        self.contract.check_repeatable(TypeScriptPack(), self._config(), self._folder(tmp_path))

    def test_an_unknown_kind_of_agent_instruction_gives_nothing(self) -> None:
        self.contract.check_agent_instructions(TypeScriptPack())

    def test_an_empty_folder_is_not_recognised_and_stays_empty(self, tmp_path: Path) -> None:
        self.contract.check_recognise(TypeScriptPack(), self._folder(tmp_path))

    def test_the_registry_lists_the_typescript_pack(self) -> None:
        registry = Registry(contracts=[LanguagePack.CONTRACT])
        assert "typescript" in registry.names(RegistryKind.LANGUAGE_PACK)
        assert registry.get(RegistryKind.LANGUAGE_PACK, "typescript") is TypeScriptPack

    def test_the_pack_imports_no_other_pack(self) -> None:
        root = Path(__file__).resolve().parents[5] / "src" / "hscaffold" / "extension" / "pack" / "typescript"
        files = sorted(root.rglob("*.py"))
        assert files
        for file in files:
            tree = ast.parse(file.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names: List[str] = []
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    names = [node.module]
                for name in names:
                    if name.startswith("hscaffold.extension.pack"):
                        assert name == "hscaffold.extension.pack.pack" or name.startswith(
                            "hscaffold.extension.pack.typescript"
                        ), f"{file} imports {name}"
