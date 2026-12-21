from __future__ import annotations

import logging
from pathlib import Path
from typing import ClassVar, List, Tuple

import pytest

from hscaffold.extension.pack.typescript.settings.eslint import EslintSettingReader
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError
from hscaffold.model.extension.pack.settings.setting import PackSetting


class TestEslintSettingReader:
    SAMPLE: ClassVar[str] = (
        "import tseslint from 'typescript-eslint';\n"
        "// a comment with a { that is never closed\n"
        "export default tseslint.config(\n"
        "  {\n"
        "    files: ['**/*.ts'],\n"
        "    rules: {\n"
        "      'no-console': 'error',\n"
        "      eqeqeq: ['warn', 'always'],\n"
        "      /* a block comment\n"
        "         over two lines */\n"
        "      '@typescript-eslint/no-explicit-any': 2,\n"
        "      'no-debugger': 'off',\n"
        "      // 'no-alert': 'error',\n"
        '      "prefer-const": "warn",\n'
        "    },\n"
        "  },\n"
        ");\n"
    )
    EXPECTED: ClassVar[List[Tuple[str, int]]] = [
        ("ESLint rule no-console is set to error.", 7),
        ("ESLint rule eqeqeq is set to warn.", 8),
        ("ESLint rule @typescript-eslint/no-explicit-any is set to error.", 11),
        ("ESLint rule prefer-const is set to warn.", 14),
    ]

    def _read(self, tmp_path: Path, text: str, newline: str = "\n") -> List[PackSetting]:
        file = tmp_path / "eslint.config.js"
        file.write_bytes(text.replace("\n", newline).encode("utf-8"))
        return EslintSettingReader().settings_of(file)

    def _pairs(self, settings: List[PackSetting]) -> List[Tuple[str, int]]:
        return [(item.statement, item.line) for item in settings]

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("eslint.config.js", True),
            ("eslint.config.mjs", True),
            ("eslint.config.ts", True),
            ("package.json", False),
            (".prettierrc", False),
            ("tsconfig.json", False),
            (".eslintrc.json", False),
        ],
    )
    def test_it_accepts_only_its_own_file_names(self, name: str, expected: bool) -> None:
        assert EslintSettingReader().accepts(name) is expected

    def test_each_rule_is_a_setting_with_its_statement_line_and_command_in_file_order(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.SAMPLE)
        assert self._pairs(settings) == self.EXPECTED
        assert {item.command for item in settings} == {"pnpm run lint"}

    def test_a_relative_path_gives_its_posix_form(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "eslint.config.js").write_text(self.SAMPLE, encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        settings = EslintSettingReader().settings_of(Path("web/eslint.config.js"))
        assert {item.file for item in settings} == {"web/eslint.config.js"}

    def test_an_absolute_path_gives_the_file_name(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.SAMPLE)
        assert {item.file for item in settings} == {"eslint.config.js"}

    def test_a_file_with_windows_line_ends_gives_the_same_lines(self, tmp_path: Path) -> None:
        assert self._pairs(self._read(tmp_path, self.SAMPLE, newline="\r\n")) == self.EXPECTED

    def test_a_file_with_a_byte_order_mark_gives_the_same_lines(self, tmp_path: Path) -> None:
        file = tmp_path / "eslint.config.js"
        file.write_bytes(b"\xef\xbb\xbf" + self.SAMPLE.encode("utf-8"))
        assert self._pairs(EslintSettingReader().settings_of(file)) == self.EXPECTED

    @pytest.mark.parametrize(
        ("text", "line"),
        [
            ("export default {\n  rules: {\n    'no-console': 'error',\n};\n", 1),
            ("export default {\n  rules: {\n    'no-console': 'error',\n  },\n}};\n", 5),
            ("export default {\n  rules: {\n    'no-console': 'error,\n  },\n};\n", 3),
            ("export default {\n  rules: {},\n};\n/* never closed\n", 4),
        ],
    )
    def test_a_broken_file_is_unreadable_and_names_the_file_and_the_line(
        self, tmp_path: Path, text: str, line: int
    ) -> None:
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            self._read(tmp_path, text)
        assert raised.value.pack_id == "typescript"
        assert "eslint.config.js" in raised.value.cause
        assert f"line {line}" in raised.value.cause

    @pytest.mark.parametrize(
        "text",
        ["export default [];\n", "export default { files: ['**/*.ts'] };\n", "export default { rules: {} };\n"],
    )
    def test_a_config_with_no_rules_gives_no_setting(self, tmp_path: Path, text: str) -> None:
        assert self._read(tmp_path, text) == []

    def test_two_calls_give_equal_answers(self, tmp_path: Path) -> None:
        file = tmp_path / "eslint.config.js"
        file.write_text(self.SAMPLE, encoding="utf-8")
        reader = EslintSettingReader()
        assert reader.settings_of(file) == reader.settings_of(file)

    def test_each_setting_carries_its_key_and_tool(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.SAMPLE)
        assert [item.key for item in settings] == [
            "rules.no-console",
            "rules.eqeqeq",
            "rules.@typescript-eslint/no-explicit-any",
            "rules.prefer-const",
        ]
        assert {item.tool for item in settings} == {"eslint"}

    def test_a_rule_name_holding_a_token_is_shown_as_its_key(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        token = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
        text = "export default {\n  rules: {\n    '" + token + "': 'error',\n  },\n};\n"
        with caplog.at_level(logging.DEBUG):
            settings = self._read(tmp_path, text)
        assert all(token not in item.statement for item in settings)
        assert all(token not in record.getMessage() for record in caplog.records)
