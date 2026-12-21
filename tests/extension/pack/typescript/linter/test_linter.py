from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List

import pytest

from hscaffold.extension.pack.typescript.linter.linter import TypeScriptLinter
from hscaffold.model.extension.pack.exception import (
    SELanguagePackSettingsUnreadableError,
    SELanguagePackSettingsUnsupportedError,
)


class TestTypeScriptLinter:
    PATTERNS: ClassVar[List[str]] = [
        "eslint.config.*",
        ".eslintrc",
        ".eslintrc.*",
        ".prettierrc",
        ".prettierrc.*",
        "prettier.config.*",
        "tsconfig.json",
        "tsconfig.*.json",
    ]

    def _write(self, tmp_path: Path, name: str, text: str) -> Path:
        file = tmp_path / name
        file.write_text(text, encoding="utf-8")
        return file

    def test_config_files_are_the_patterns_in_order(self) -> None:
        assert TypeScriptLinter().config_files() == self.PATTERNS

    def test_the_patterns_are_the_pinned_ones(self) -> None:
        assert list(TypeScriptLinter.PATTERNS) == self.PATTERNS

    def test_a_vite_configuration_gives_no_settings(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "vite.config.ts", "export default {};\n")
        assert TypeScriptLinter().read_settings(file) == []

    @pytest.mark.parametrize("name", [".eslintrc.js", ".prettierrc.toml", "prettier.config.js"])
    def test_a_matched_file_with_no_reader_is_unsupported_and_named(self, tmp_path: Path, name: str) -> None:
        file = self._write(tmp_path, name, "x\n")
        with pytest.raises(SELanguagePackSettingsUnsupportedError) as raised:
            TypeScriptLinter().read_settings(file)
        assert raised.value.pack_id == "typescript"
        assert name in raised.value.cause

    def test_a_strict_tsconfig_gives_the_strict_statement_with_its_line_key_and_tool(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "tsconfig.json", '{\n  "compilerOptions": {\n    "strict": true\n  }\n}\n')
        settings = TypeScriptLinter().read_settings(file)
        assert [(item.statement, item.line, item.key, item.tool) for item in settings] == [
            ("TypeScript compiles in strict mode.", 3, "compilerOptions.strict", "tsc")
        ]

    def test_an_invalid_tsconfig_is_unreadable_and_names_the_line(self, tmp_path: Path) -> None:
        file = self._write(
            tmp_path, "tsconfig.json", '{\n  "compilerOptions": {\n    "strict": true\n    "target": "ES2022"\n  }\n}\n'
        )
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            TypeScriptLinter().read_settings(file)
        assert "tsconfig.json" in raised.value.cause
        assert "line 4" in raised.value.cause
