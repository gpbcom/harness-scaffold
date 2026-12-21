from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.linter.mypy.mypy import MypySettingReader
from hscaffold.model.extension.pack.exception import SELanguagePackSettingsUnreadableError


class TestMypySettingReader:
    STRICT = "Python code passes mypy in strict mode."

    def _write(self, folder: Path, name: str, text: str) -> Path:
        file = folder / name
        file.write_text(text, encoding="utf-8")
        return file

    @pytest.mark.parametrize(
        ("name", "text", "line", "key"),
        [
            ("pyproject.toml", '[project]\nname = "demo"\n\n[tool.mypy]\nstrict = true\n', 5, "tool.mypy.strict"),
            ("mypy.ini", "[mypy]\nstrict = True\n", 2, "mypy.strict"),
            (".mypy.ini", "[mypy]\nstrict = True\n", 2, "mypy.strict"),
            ("setup.cfg", "[metadata]\nname = demo\n\n[mypy]\nstrict = True\n", 5, "mypy.strict"),
        ],
    )
    def test_strict_mode_gives_one_statement_with_its_line(
        self, tmp_path: Path, name: str, text: str, line: int, key: str
    ) -> None:
        settings = MypySettingReader().settings_of(self._write(tmp_path, name, text))
        strict = [setting for setting in settings if setting.statement == self.STRICT]
        assert len(strict) == 1
        assert (strict[0].file, strict[0].line, strict[0].key) == (name, line, key)
        assert (strict[0].tool, strict[0].command) == ("mypy", "uv run mypy")

    @pytest.mark.parametrize(
        ("name", "text"),
        [
            ("pyproject.toml", "[tool.mypy]\nstrict = false\n"),
            ("mypy.ini", "[mypy]\nstrict = False\n"),
        ],
    )
    def test_strict_mode_turned_off_gives_no_statement(self, tmp_path: Path, name: str, text: str) -> None:
        settings = MypySettingReader().settings_of(self._write(tmp_path, name, text))
        assert self.STRICT not in [setting.statement for setting in settings]

    @pytest.mark.parametrize(
        ("name", "text"),
        [
            ("pyproject.toml", '[[tool.mypy.overrides]]\nmodule = "x.*"\nstrict = true\n'),
            ("mypy.ini", "[mypy-x.*]\nstrict = True\n"),
            ("setup.cfg", "[mypy-x.*]\nstrict = True\n"),
        ],
    )
    def test_per_module_sections_give_no_setting(self, tmp_path: Path, name: str, text: str) -> None:
        assert MypySettingReader().settings_of(self._write(tmp_path, name, text)) == []

    @pytest.mark.parametrize(
        ("name", "text"),
        [
            ("pyproject.toml", '[tool.mypy]\nfiles = ["src"]\nexclude = ["build"]\nmypy_path = "stubs"\n'),
            ("pyproject.toml", '[tool.mypy]\ncache_dir = ".cache"\nplugins = ["pydantic.mypy"]\n'),
            ("mypy.ini", "[mypy]\nfiles = src\nexclude = build\nmypy_path = stubs\ncache_dir = .c\nplugins = a\n"),
        ],
    )
    def test_files_paths_and_plugins_give_no_setting(self, tmp_path: Path, name: str, text: str) -> None:
        assert MypySettingReader().settings_of(self._write(tmp_path, name, text)) == []

    def test_a_pyproject_without_a_mypy_table_gives_nothing(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", '[project]\nname = "demo"\n')
        assert MypySettingReader().settings_of(file) == []

    def test_a_toml_syntax_error_names_the_file_and_its_line(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "pyproject.toml", "[tool.mypy]\nstrict = true\nbroken = = 1\n")
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            MypySettingReader().settings_of(file)
        assert "pyproject.toml" in raised.value.cause
        assert "line 3" in raised.value.cause

    def test_an_ini_syntax_error_names_the_file_and_its_line(self, tmp_path: Path) -> None:
        file = self._write(tmp_path, "mypy.ini", "[mypy]\nstrict = True\nbroken line without a delimiter\n")
        with pytest.raises(SELanguagePackSettingsUnreadableError) as raised:
            MypySettingReader().settings_of(file)
        assert "mypy.ini" in raised.value.cause
        assert "line 3" in raised.value.cause

    def test_the_file_is_never_changed(self, tmp_path: Path) -> None:
        text = "[tool.mypy]\nstrict = true\n"
        file = self._write(tmp_path, "pyproject.toml", text)
        reader = MypySettingReader()
        assert reader.settings_of(file) == reader.settings_of(file)
        assert file.read_text(encoding="utf-8") == text

    @pytest.mark.parametrize(
        ("name", "accepted"),
        [
            ("pyproject.toml", True),
            ("mypy.ini", True),
            (".mypy.ini", True),
            ("setup.cfg", True),
            ("ruff.toml", False),
            ("pytest.ini", False),
        ],
    )
    def test_it_accepts_the_names_of_the_mypy_files(self, name: str, accepted: bool) -> None:
        assert MypySettingReader().accepts(name) is accepted
