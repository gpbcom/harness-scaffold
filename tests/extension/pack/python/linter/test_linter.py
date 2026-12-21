from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.linter.linter import PythonLinter
from hscaffold.model.extension.pack.exception import (
    SELanguagePackSettingsUnreadableError,
    SELanguagePackSettingsUnsupportedError,
)


class TestPythonLinter:
    def _write(self, folder: Path, name: str, text: str) -> Path:
        file = folder / name
        file.write_text(text, encoding="utf-8")
        return file

    def test_the_patterns_are_those_of_the_interface(self) -> None:
        assert PythonLinter.PATTERNS == (
            "pyproject.toml",
            "ruff.toml",
            ".ruff.toml",
            "mypy.ini",
            ".mypy.ini",
            "setup.cfg",
            ".editorconfig",
            "pytest.ini",
        )

    def test_config_files_give_the_patterns_in_order(self) -> None:
        linter = PythonLinter()
        assert linter.config_files() == list(PythonLinter.PATTERNS)
        assert linter.config_files() == linter.config_files()

    def test_a_pyproject_gives_the_ruff_settings_then_the_mypy_ones(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", "[tool.ruff]\nline-length = 120\n\n[tool.mypy]\nstrict = true\n")
        settings = PythonLinter().read_settings(file)
        assert [(setting.tool, setting.line) for setting in settings] == [("ruff", 2), ("mypy", 5)]

    def test_a_ruff_toml_gives_its_settings(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "ruff.toml", "line-length = 100\n")
        assert [setting.statement for setting in PythonLinter().read_settings(file)] == [
            "Lines are at most 100 characters."
        ]

    def test_an_editorconfig_gives_its_settings(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, ".editorconfig", "[*.py]\nmax_line_length = 120\n")
        assert [setting.tool for setting in PythonLinter().read_settings(file)] == ["editorconfig"]

    def test_a_pyproject_with_only_a_project_table_gives_nothing(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", '[project]\nname = "demo"\n')
        assert PythonLinter().read_settings(file) == []

    @pytest.mark.parametrize("name", ["vite.config.ts", "package.json", "README.md"])
    def test_a_name_no_pattern_matches_gives_nothing(self, tmp_path: Path, name: str) -> None:
        file = self._write(tmp_path, name, "export default {}\n")
        assert PythonLinter().read_settings(file) == []

    def test_a_pytest_ini_is_refused_as_unsupported(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pytest.ini", "[pytest]\naddopts = -q\n")
        with pytest.raises(SELanguagePackSettingsUnsupportedError) as raised:
            PythonLinter().read_settings(file)
        assert raised.value.pack_id == "python"
        assert raised.value.cause == "The file pytest.ini has no reader in the python pack."
        assert raised.value.action

    def test_an_unsupported_file_is_an_unreadable_one(self) -> None:
        assert issubclass(SELanguagePackSettingsUnsupportedError, SELanguagePackSettingsUnreadableError)

    def test_a_syntax_error_propagates_with_its_line(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", "[tool.ruff]\nline-length = 120\nbroken = = 1\n")
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            PythonLinter().read_settings(file)
        assert "pyproject.toml" in raised.value.cause
        assert "line 3" in raised.value.cause

    def test_the_file_is_never_changed(self, tmp_path: Path) -> None:
        text = "[tool.ruff]\nline-length = 120\n"
        file = self._write(tmp_path, "pyproject.toml", text)
        PythonLinter().read_settings(file)
        assert file.read_text(encoding="utf-8") == text
