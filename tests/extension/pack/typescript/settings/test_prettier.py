from __future__ import annotations

import logging
from pathlib import Path
from typing import ClassVar, List, Tuple

import pytest

from hscaffold.extension.pack.typescript.settings.prettier import PrettierSettingReader
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError
from hscaffold.model.extension.pack.settings.setting import PackSetting


class TestPrettierSettingReader:
    JSON_SAMPLE: ClassVar[str] = (
        "{\n"
        '  "$schema": "https://json.schemastore.org/prettierrc",\n'
        '  "semi": false,\n'
        '  "tabWidth": 4,\n'
        '  "overrides": [\n'
        '    {"files": "*.md", "options": {"semi": true}}\n'
        "  ],\n"
        '  "singleQuote": true\n'
        "}\n"
    )
    JSON_EXPECTED: ClassVar[List[Tuple[str, int]]] = [
        ("Prettier option semi is false.", 3),
        ("Prettier option tabWidth is 4.", 4),
        ("Prettier option singleQuote is true.", 8),
    ]
    YAML_SAMPLE: ClassVar[str] = (
        "# the style\n"
        "semi: false\n"
        "printWidth: 100\n"
        'trailingComma: "all"\n'
        "overrides:\n"
        '  - files: "*.md"\n'
        "singleQuote: true\n"
    )
    YAML_EXPECTED: ClassVar[List[Tuple[str, int]]] = [
        ("Prettier option semi is false.", 2),
        ("Prettier option printWidth is 100.", 3),
        ('Prettier option trailingComma is "all".', 4),
        ("Prettier option singleQuote is true.", 7),
    ]

    def _read(
        self, tmp_path: Path, text: str, name: str = ".prettierrc.json", newline: str = "\n"
    ) -> List[PackSetting]:
        file = tmp_path / name
        file.write_bytes(text.replace("\n", newline).encode("utf-8"))
        return PrettierSettingReader().settings_of(file)

    def _pairs(self, settings: List[PackSetting]) -> List[Tuple[str, int]]:
        return [(item.statement, item.line) for item in settings]

    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            (".prettierrc", True),
            (".prettierrc.json", True),
            (".prettierrc.yaml", True),
            (".prettierrc.yml", True),
            ("package.json", False),
            ("eslint.config.js", False),
            (".prettierrc.js", False),
            ("tsconfig.json", False),
        ],
    )
    def test_it_accepts_only_its_own_file_names(self, name: str, expected: bool) -> None:
        assert PrettierSettingReader().accepts(name) is expected

    def test_a_json_file_gives_each_option_but_the_schema_and_the_overrides(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.JSON_SAMPLE)
        assert self._pairs(settings) == self.JSON_EXPECTED
        assert {item.command for item in settings} == {"pnpm exec prettier --check ."}

    @pytest.mark.parametrize("name", [".prettierrc", ".prettierrc.yaml", ".prettierrc.yml"])
    def test_a_yaml_file_gives_each_option_but_the_overrides(self, tmp_path: Path, name: str) -> None:
        assert self._pairs(self._read(tmp_path, self.YAML_SAMPLE, name)) == self.YAML_EXPECTED

    def test_a_relative_path_gives_its_posix_form(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        (tmp_path / "web").mkdir()
        (tmp_path / "web" / ".prettierrc.json").write_text(self.JSON_SAMPLE, encoding="utf-8")
        monkeypatch.chdir(tmp_path)
        settings = PrettierSettingReader().settings_of(Path("web/.prettierrc.json"))
        assert {item.file for item in settings} == {"web/.prettierrc.json"}

    def test_an_absolute_path_gives_the_file_name(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.JSON_SAMPLE)
        assert {item.file for item in settings} == {".prettierrc.json"}

    def test_a_file_with_windows_line_ends_gives_the_same_lines(self, tmp_path: Path) -> None:
        assert self._pairs(self._read(tmp_path, self.JSON_SAMPLE, newline="\r\n")) == self.JSON_EXPECTED
        assert self._pairs(self._read(tmp_path, self.YAML_SAMPLE, ".prettierrc", "\r\n")) == self.YAML_EXPECTED

    def test_a_file_with_a_byte_order_mark_gives_the_same_lines(self, tmp_path: Path) -> None:
        file = tmp_path / ".prettierrc.json"
        file.write_bytes(b"\xef\xbb\xbf" + self.JSON_SAMPLE.encode("utf-8"))
        assert self._pairs(PrettierSettingReader().settings_of(file)) == self.JSON_EXPECTED

    @pytest.mark.parametrize(
        ("name", "text", "line"),
        [
            (".prettierrc.json", '{\n  "semi": false\n  "tabWidth": 4\n}\n', 3),
            (".prettierrc", "semi: false\n  bad: indent\n", 2),
            (".prettierrc.json", '["semi", "tabWidth"]\n', 1),
            (".prettierrc", "- semi\n- tabWidth\n", 1),
        ],
    )
    def test_a_broken_file_is_unreadable_and_names_the_file_and_the_line(
        self, tmp_path: Path, name: str, text: str, line: int
    ) -> None:
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            self._read(tmp_path, text, name)
        assert raised.value.pack_id == "typescript"
        assert name in raised.value.cause
        assert f"line {line}" in raised.value.cause

    @pytest.mark.parametrize("text", ["", "\n", "# only a comment\n", "{}\n"])
    def test_an_empty_file_gives_no_setting(self, tmp_path: Path, text: str) -> None:
        assert self._read(tmp_path, text, ".prettierrc") == []

    def test_two_calls_give_equal_answers(self, tmp_path: Path) -> None:
        file = tmp_path / ".prettierrc.json"
        file.write_text(self.JSON_SAMPLE, encoding="utf-8")
        reader = PrettierSettingReader()
        assert reader.settings_of(file) == reader.settings_of(file)

    def test_each_setting_carries_its_key_and_tool(self, tmp_path: Path) -> None:
        settings = self._read(tmp_path, self.JSON_SAMPLE)
        assert [item.key for item in settings] == ["semi", "tabWidth", "singleQuote"]
        assert {item.tool for item in settings} == {"prettier"}

    def test_a_value_holding_a_token_is_shown_as_its_key(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        token = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"
        with caplog.at_level(logging.DEBUG):
            settings = self._read(tmp_path, '{\n  "plugin": "' + token + '"\n}\n')
        assert [item.statement for item in settings] == ["Prettier option plugin is plugin."]
        assert all(token not in record.getMessage() for record in caplog.records)
