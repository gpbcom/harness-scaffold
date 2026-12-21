from __future__ import annotations

import logging
from pathlib import Path
from typing import ClassVar, List, Tuple

import pytest

from hscaffold.extension.pack.typescript.settings.tsconfig import TsconfigSettingReader
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError
from hscaffold.model.extension.pack.settings.setting import PackSetting


class TestTsconfigSettingReader:
    SAMPLE: ClassVar[str] = (
        "{\n"
        "  // the base\n"
        '  "extends": "https://example.com/base//tsconfig.json",\n'
        '  "compilerOptions": {\n'
        "    /* be strict\n"
        "       about it */\n"
        '    "strict": true,\n'
        '    "target": "ES2022", // modern\n'
        '    "lib": ["ES2022", "DOM"],\n'
        "  },\n"
        '  "include": ["src"],\n'
        "}\n"
    )
    EXPECTED: ClassVar[List[Tuple[str, int]]] = [
        ("TypeScript compiles in strict mode.", 7),
        ('TypeScript compiler option target is "ES2022".', 8),
        ('TypeScript compiler option lib is ["ES2022", "DOM"].', 9),
    ]

    def _read(self, tmp_path: Path, text: str, newline: str = "\n") -> List[PackSetting]:
        file = tmp_path / "tsconfig.json"
        file.write_bytes(text.replace("\n", newline).encode("utf-8"))
        return TsconfigSettingReader().settings_of(file)

    def _pairs(self, settings: List[PackSetting]) -> List[Tuple[str, int]]:
        return [(item.statement, item.line) for item in settings]

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("tsconfig.json", True),
            ("tsconfig.app.json", True),
            ("tsconfig.node.json", True),
            ("package.json", False),
            ("eslint.config.js", False),
            (".prettierrc", False),
            ("tsconfig.json.bak", False),
            ("tsconfig.app.jsonc", False),
        ],
    )
    def test_it_accepts_only_its_own_file_names(self, name: str, expected: bool) -> None:
        assert TsconfigSettingReader().accepts(name) is expected

    def test_each_compiler_option_is_a_setting_with_its_statement_line_and_command(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.SAMPLE)
        assert self._pairs(settings) == self.EXPECTED
        assert {item.command for item in settings} == {"pnpm run typecheck"}

    def test_a_relative_path_gives_its_posix_form(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / "tsconfig.json").write_text(self.SAMPLE, encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        settings = TsconfigSettingReader().settings_of(Path("web/tsconfig.json"))
        assert {item.file for item in settings} == {"web/tsconfig.json"}

    def test_an_absolute_path_gives_the_file_name(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.SAMPLE)
        assert {item.file for item in settings} == {"tsconfig.json"}

    def test_a_file_with_windows_line_ends_gives_the_same_lines(self, tmp_path: Path) -> None:
        assert self._pairs(self._read(tmp_path, self.SAMPLE, newline="\r\n")) == self.EXPECTED

    def test_a_file_with_a_byte_order_mark_gives_the_same_lines(self, tmp_path: Path) -> None:
        file = tmp_path / "tsconfig.json"
        file.write_bytes(b"\xef\xbb\xbf" + self.SAMPLE.encode("utf-8"))
        assert self._pairs(TsconfigSettingReader().settings_of(file)) == self.EXPECTED

    def test_a_missing_comma_is_unreadable_and_names_the_file_and_the_line(self, tmp_path: Path) -> None:
        text = '{\n  "compilerOptions": {\n    "strict": true\n    "target": "ES2022"\n  }\n}\n'
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            self._read(tmp_path, text)
        assert raised.value.pack_id == "typescript"
        assert "tsconfig.json" in raised.value.cause
        assert "line 4" in raised.value.cause

    @pytest.mark.parametrize("text", ["{}\n", '{\n  "include": ["src"]\n}\n', '{\n  "compilerOptions": {}\n}\n'])
    def test_a_config_with_no_compiler_options_gives_no_setting(self, tmp_path: Path, text: str) -> None:
        assert self._read(tmp_path, text) == []

    def test_two_calls_give_equal_answers(self, tmp_path: Path) -> None:
        file = tmp_path / "tsconfig.json"
        file.write_text(self.SAMPLE, encoding="utf-8")
        reader = TsconfigSettingReader()
        assert reader.settings_of(file) == reader.settings_of(file)

    def test_each_setting_carries_its_key_and_tool(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.SAMPLE)
        assert [item.key for item in settings] == [
            "compilerOptions.strict",
            "compilerOptions.target",
            "compilerOptions.lib",
        ]
        assert {item.tool for item in settings} == {"tsc"}

    def test_a_value_holding_a_token_is_shown_as_its_key(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        token = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
        text = '{\n  "compilerOptions": {\n    "jsxImportSource": "' + token + '"\n  }\n}\n'
        with caplog.at_level(logging.DEBUG):
            settings = self._read(tmp_path, text)
        assert [item.statement for item in settings] == [
            "TypeScript compiler option jsxImportSource is jsxImportSource."
        ]
        assert all(token not in record.getMessage() for record in caplog.records)

    @pytest.mark.parametrize(
        "option",
        ["outDir", "rootDir", "baseUrl", "paths", "declarationDir", "tsBuildInfoFile", "typeRoots", "plugins"],
    )
    def test_a_path_only_option_gives_no_setting(self, tmp_path: Path, option: str) -> None:
        text = '{\n  "compilerOptions": {\n    "' + option + '": "./x"\n  }\n}\n'
        assert self._read(tmp_path, text) == []
