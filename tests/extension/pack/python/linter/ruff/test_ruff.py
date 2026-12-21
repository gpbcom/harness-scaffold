from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.linter.ruff.ruff import RuffSettingReader
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError
from hscaffold.model.extension.pack.settings.setting import PackSetting


class TestRuffSettingReader:
    TOKEN = "ghp_" + "a1B2c3D4e5" * 3 + "a1B2c3"

    def _write(self, folder: Path, name: str, text: str) -> Path:
        file = folder / name
        file.write_text(text, encoding="utf-8")
        return file

    def _facts(self, settings: List[PackSetting]) -> List[Tuple[str, int, str, str]]:
        return [(setting.statement, setting.line, str(setting.tool), str(setting.command)) for setting in settings]

    def test_a_pyproject_gives_the_line_length_and_one_statement_per_family(self, tmp_path: Path) -> None:
        file = self._write(
            tmp_path,
            "pyproject.toml",
            '[project]\nname = "demo"\n\n[tool.ruff]\nline-length = 120\n\n'
            '[tool.ruff.lint]\nselect = ["E", "F", "I"]\n',
        )
        settings = RuffSettingReader().settings_of(file)
        assert self._facts(settings) == [
            ("Lines are at most 120 characters.", 5, "ruff", "uv run ruff check"),
            ("Ruff rule family E is enforced.", 8, "ruff", "uv run ruff check"),
            ("Ruff rule family F is enforced.", 8, "ruff", "uv run ruff check"),
            ("Ruff rule family I is enforced.", 8, "ruff", "uv run ruff check"),
        ]
        assert [setting.file for setting in settings] == ["pyproject.toml"] * 4
        assert [setting.key for setting in settings] == [
            "tool.ruff.line-length",
            "tool.ruff.lint.select",
            "tool.ruff.lint.select",
            "tool.ruff.lint.select",
        ]

    @pytest.mark.parametrize("name", ["ruff.toml", ".ruff.toml"])
    def test_a_ruff_toml_gives_the_same_settings(self, tmp_path: Path, name: str) -> None:
        file = self._write(tmp_path, name, 'line-length = 120\n\n[lint]\nselect = ["E", "F", "I"]\n')
        settings = RuffSettingReader().settings_of(file)
        assert self._facts(settings) == [
            ("Lines are at most 120 characters.", 1, "ruff", "uv run ruff check"),
            ("Ruff rule family E is enforced.", 4, "ruff", "uv run ruff check"),
            ("Ruff rule family F is enforced.", 4, "ruff", "uv run ruff check"),
            ("Ruff rule family I is enforced.", 4, "ruff", "uv run ruff check"),
        ]
        assert settings[0].key == "line-length"
        assert {setting.file for setting in settings} == {name}

    def test_extend_select_gives_its_families_too(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "ruff.toml", '[lint]\nextend-select = ["B"]\n')
        statements = [setting.statement for setting in RuffSettingReader().settings_of(file)]
        assert "Ruff rule family B is enforced." in statements

    def test_the_legacy_top_level_select_gives_its_families(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", '[tool.ruff]\nselect = ["E"]\n')
        settings = RuffSettingReader().settings_of(file)
        assert [(setting.statement, setting.line) for setting in settings] == [("Ruff rule family E is enforced.", 2)]

    @pytest.mark.parametrize(
        "text",
        [
            '[tool.ruff.lint.per-file-ignores]\n"tests/*" = ["S101"]\n',
            '[tool.ruff]\nexclude = ["build"]\nextend-exclude = ["gen"]\ninclude = ["*.py"]\n',
            '[tool.ruff]\nsrc = ["src"]\ncache-dir = ".cache"\nnamespace-packages = ["a/b"]\n',
        ],
    )
    def test_ignores_excludes_and_paths_give_no_setting(self, tmp_path: Path, text: str) -> None:
        file = self._write(tmp_path, "pyproject.toml", text)
        assert RuffSettingReader().settings_of(file) == []

    def test_a_pyproject_without_a_ruff_table_gives_nothing(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", '[project]\nname = "demo"\n')
        assert RuffSettingReader().settings_of(file) == []

    def test_a_syntax_error_names_the_file_and_its_line(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", "[tool.ruff]\nline-length = 120\nbroken = = 1\n")
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            RuffSettingReader().settings_of(file)
        assert raised.value.pack_id == "python"
        assert "pyproject.toml" in raised.value.cause
        assert "line 3" in raised.value.cause

    def test_a_code_that_looks_like_a_token_is_shown_by_its_key(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        file = self._write(tmp_path, "pyproject.toml", f'[tool.ruff.lint]\nselect = ["{self.TOKEN}"]\n')
        with caplog.at_level(logging.DEBUG):
            settings = RuffSettingReader().settings_of(file)
        assert len(settings) == 1
        assert "tool.ruff.lint.select" in settings[0].statement
        for setting in settings:
            assert self.TOKEN not in repr(setting)
        assert self.TOKEN not in caplog.text

    def test_a_syntax_error_never_quotes_a_token(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        file = self._write(tmp_path, "pyproject.toml", f'[tool.ruff]\nx = 1\nbroken = = "{self.TOKEN}"\n')
        with caplog.at_level(logging.DEBUG), pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            RuffSettingReader().settings_of(file)
        assert self.TOKEN not in raised.value.cause
        assert self.TOKEN not in raised.value.action
        assert self.TOKEN not in caplog.text

    def test_the_file_is_never_changed(self, tmp_path: Path) -> None:
        text = "[tool.ruff]\nline-length = 120\n"
        file = self._write(tmp_path, "pyproject.toml", text)
        reader = RuffSettingReader()
        assert reader.settings_of(file) == reader.settings_of(file)
        assert file.read_text(encoding="utf-8") == text

    @pytest.mark.parametrize(
        ("name", "accepted"),
        [
            ("pyproject.toml", True),
            ("ruff.toml", True),
            (".ruff.toml", True),
            ("mypy.ini", False),
            ("vite.config.ts", False),
        ],
    )
    def test_it_accepts_the_names_of_the_ruff_files(self, name: str, accepted: bool) -> None:
        assert RuffSettingReader().accepts(name) is accepted
