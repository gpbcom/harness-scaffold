from __future__ import annotations

import ast
from pathlib import Path
from typing import List

import pytest

from hscaffold.extension.pack.generic.generic import GenericPack
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.file.enums import CommentStyle
from hscaffold.model.extension.pack.description.description import PackDescription
from hscaffold.model.extension.pack.description.style.style import ExtensionCommentStyle
from hscaffold.model.extension.registry.enums import RegistryKind


class TestGenericDescription:
    EXTENSIONS = [".go", ".rs", ".java", ".kt", ".rb", ".php", ".ex", ".exs", ".cs"]
    HASH = {".rb", ".ex", ".exs"}

    def test_describe_equals_the_pinned_description(self) -> None:
        expected = PackDescription(
            id="generic",
            name="Generic",
            extensions=self.EXTENSIONS,
            interface_version="1",
            toolchains=["default"],
            comment_styles=[
                ExtensionCommentStyle(
                    extension=extension, style=CommentStyle.HASH if extension in self.HASH else CommentStyle.SLASH
                )
                for extension in self.EXTENSIONS
            ],
        )
        assert GenericPack().describe() == expected

    @pytest.mark.parametrize("extension", EXTENSIONS)
    def test_each_extension_has_a_comment_style(self, extension: str) -> None:
        styles = {entry.extension: entry.style for entry in GenericPack().describe().comment_styles}
        assert extension in styles
        assert styles[extension] == (CommentStyle.HASH if extension in self.HASH else CommentStyle.SLASH)

    def test_the_only_toolchain_is_the_default_one(self) -> None:
        assert GenericPack().describe().toolchains == ["default"]

    def test_the_pack_takes_its_commands_from_the_configuration(self) -> None:
        assert GenericPack.TAKES_COMMANDS is True

    def test_the_registry_lists_the_generic_pack(self) -> None:
        registry = Registry(contracts=[LanguagePack.CONTRACT])
        assert "generic" in registry.names(RegistryKind.LANGUAGE_PACK)

    def test_the_registry_loads_the_generic_pack(self) -> None:
        registry = Registry(contracts=[LanguagePack.CONTRACT])
        assert registry.get(RegistryKind.LANGUAGE_PACK, "generic") is GenericPack

    def test_the_pack_imports_no_other_pack(self) -> None:
        root = Path(__file__).resolve().parents[4] / "src" / "hscaffold" / "extension" / "pack" / "generic"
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
                    parts = name.split(".")
                    if parts[:3] == ["hscaffold", "extension", "pack"] and (root.parent / parts[3]).is_dir():
                        assert parts[3] == root.name, f"{file} imports {name}"
