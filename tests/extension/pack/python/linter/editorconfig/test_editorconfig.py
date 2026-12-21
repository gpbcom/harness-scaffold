from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.linter.editorconfig.editorconfig import EditorConfigSettingReader


class TestEditorConfigSettingReader:
    def _write(self, folder: Path, text: str) -> Path:
        file = folder / ".editorconfig"
        file.write_text(text, encoding="utf-8")
        return file

    def test_a_python_section_gives_the_line_length(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "root = true\n\n[*.py]\nindent_style = space\nmax_line_length = 120\n")
        settings = EditorConfigSettingReader().settings_of(file)
        assert len(settings) == 1
        setting = settings[0]
        assert setting.statement == "Lines are at most 120 characters."
        assert (setting.file, setting.line) == (".editorconfig", 5)
        assert setting.key == "[*.py].max_line_length"
        assert setting.tool == "editorconfig"
        assert setting.command is None

    @pytest.mark.parametrize("glob", ["*", "*.py", "*.{py,pyi}"])
    def test_every_glob_that_covers_python_files_counts(self, tmp_path: Path, glob: str) -> None:
        file = self._write(tmp_path, f"[{glob}]\nmax_line_length = 100\n")
        settings = EditorConfigSettingReader().settings_of(file)
        assert [(setting.statement, setting.key) for setting in settings] == [
            ("Lines are at most 100 characters.", f"[{glob}].max_line_length")
        ]

    @pytest.mark.parametrize("glob", ["*.md", "*.{js,ts}", "Makefile"])
    def test_a_glob_that_misses_python_files_gives_nothing(self, tmp_path: Path, glob: str) -> None:
        file = self._write(tmp_path, f"[{glob}]\nmax_line_length = 80\n")
        assert EditorConfigSettingReader().settings_of(file) == []

    def test_a_file_without_a_line_length_gives_nothing(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "root = true\n\n[*.py]\nindent_style = space\n")
        assert EditorConfigSettingReader().settings_of(file) == []

    def test_the_file_is_never_changed(self, tmp_path: Path) -> None:
        text = "[*.py]\nmax_line_length = 120\n"
        file = self._write(tmp_path, text)
        reader = EditorConfigSettingReader()
        assert reader.settings_of(file) == reader.settings_of(file)
        assert file.read_text(encoding="utf-8") == text

    @pytest.mark.parametrize(
        ("name", "accepted"),
        [(".editorconfig", True), ("editorconfig", False), ("pyproject.toml", False)],
    )
    def test_it_accepts_only_the_editorconfig_file(self, name: str, accepted: bool) -> None:
        assert EditorConfigSettingReader().accepts(name) is accepted
