from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.recognition.recogniser import PythonRecogniser


class TestPythonRecogniser:
    def _snapshot(self, folder: Path) -> Dict[str, Optional[str]]:
        return {
            str(path.relative_to(folder)): (path.read_text(encoding="utf-8") if path.is_file() else None)
            for path in sorted(folder.rglob("*"))
        }

    def _write(self, folder: Path, name: str, text: str = "") -> None:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")

    def test_the_interface_constants_are_those_of_the_specification(self) -> None:
        assert PythonRecogniser.MARKERS == ("pyproject.toml", "setup.py", "requirements.txt", "Pipfile")
        assert sorted(PythonRecogniser.SKIPPED) == ["__pycache__", "node_modules", "venv"]
        assert PythonRecogniser.LOCK_FILES == {
            "uv.lock": "uv",
            "poetry.lock": "poetry",
            "pdm.lock": "pdm",
            "Pipfile.lock": "pipenv",
        }
        assert PythonRecogniser.TOOL_TABLES == ("uv", "poetry", "pdm")

    def test_an_empty_folder_is_not_recognised(self, tmp_path: Path) -> None:
        assert PythonRecogniser().recognise(tmp_path) is None

    @pytest.mark.parametrize("marker", ["pyproject.toml", "setup.py", "requirements.txt", "Pipfile"])
    def test_each_marker_file_at_the_root_gives_the_root_folder(self, tmp_path: Path, marker: str) -> None:
        self._write(tmp_path, marker)
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["."]

    @pytest.mark.parametrize("marker", ["pyproject.toml", "setup.py", "requirements.txt", "Pipfile"])
    def test_each_marker_file_in_a_sub_folder_gives_that_folder(self, tmp_path: Path, marker: str) -> None:
        self._write(tmp_path / "api", marker)
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["api"]

    def test_sub_folders_are_sorted_by_name(self, tmp_path: Path) -> None:
        self._write(tmp_path / "worker", "setup.py")
        self._write(tmp_path / "api", "pyproject.toml")
        self._write(tmp_path / "docs", "README.md")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["api", "worker"]

    def test_a_marker_at_the_root_hides_the_sub_folders(self, tmp_path: Path) -> None:
        self._write(tmp_path, "setup.py")
        self._write(tmp_path / "api", "pyproject.toml")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["."]

    def test_a_marker_two_levels_down_is_not_found(self, tmp_path: Path) -> None:
        self._write(tmp_path / "services" / "api", "pyproject.toml")
        assert PythonRecogniser().recognise(tmp_path) is None

    @pytest.mark.parametrize(
        ("lock_file", "manager"),
        [("uv.lock", "uv"), ("poetry.lock", "poetry"), ("pdm.lock", "pdm"), ("Pipfile.lock", "pipenv")],
    )
    def test_each_lock_file_gives_its_package_manager(self, tmp_path: Path, lock_file: str, manager: str) -> None:
        self._write(tmp_path, "pyproject.toml")
        self._write(tmp_path, lock_file)
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == manager

    @pytest.mark.parametrize("name", ["uv", "poetry", "pdm"])
    def test_each_tool_table_gives_its_package_manager(self, tmp_path: Path, name: str) -> None:
        self._write(tmp_path, "pyproject.toml", f"[tool.{name}]\nkey = 1\n")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == name

    def test_a_lock_file_wins_over_a_tool_table(self, tmp_path: Path) -> None:
        self._write(tmp_path, "pyproject.toml", "[tool.poetry]\nname = 'demo'\n")
        self._write(tmp_path, "uv.lock")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == "uv"

    def test_a_pipfile_gives_pipenv(self, tmp_path: Path) -> None:
        self._write(tmp_path, "Pipfile")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == "pipenv"

    def test_requirements_give_pip(self, tmp_path: Path) -> None:
        self._write(tmp_path, "requirements.txt", "requests\n")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == "pip"

    def test_a_pyproject_with_no_manager_gives_none(self, tmp_path: Path) -> None:
        self._write(tmp_path, "pyproject.toml", "[project]\nname = 'demo'\n")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager is None

    def test_a_setup_py_with_no_manager_gives_none(self, tmp_path: Path) -> None:
        self._write(tmp_path, "setup.py")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager is None

    def test_the_manager_comes_from_the_root_first(self, tmp_path: Path) -> None:
        self._write(tmp_path, "requirements.txt")
        self._write(tmp_path / "api", "uv.lock")
        self._write(tmp_path / "api", "pyproject.toml")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.package_manager == "pip"

    def test_the_manager_comes_from_the_first_sub_folder_that_tells_it(self, tmp_path: Path) -> None:
        self._write(tmp_path / "api", "setup.py")
        self._write(tmp_path / "web", "poetry.lock")
        self._write(tmp_path / "web", "pyproject.toml")
        self._write(tmp_path / "worker", "uv.lock")
        self._write(tmp_path / "worker", "pyproject.toml")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["api", "web", "worker"]
        assert recognition.package_manager == "poetry"

    def test_an_invalid_toml_keeps_the_folder_with_no_manager_and_warns_without_quoting_it(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        secret = "hunter2-do-not-quote"
        self._write(tmp_path, "pyproject.toml", f"[tool.uv\npassword = {secret}\n")
        with caplog.at_level(logging.DEBUG):
            recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["."]
        assert recognition.package_manager is None
        warnings: List[logging.LogRecord] = [r for r in caplog.records if r.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert secret not in caplog.text
        assert "password" not in caplog.text
        assert "TOMLDecodeError" in warnings[0].getMessage()

    def test_an_unreadable_pyproject_keeps_the_folder_and_warns(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "pyproject.toml").write_bytes(b"\xff\xfe\x00[tool.uv]\n")
        with caplog.at_level(logging.DEBUG):
            recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["."]
        assert recognition.package_manager is None
        assert [r.levelno for r in caplog.records if r.levelno >= logging.WARNING] == [logging.WARNING]

    def test_a_valid_folder_logs_no_warning(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        self._write(tmp_path, "pyproject.toml", "[tool.uv]\n")
        with caplog.at_level(logging.DEBUG):
            PythonRecogniser().recognise(tmp_path)
        assert [r for r in caplog.records if r.levelno >= logging.WARNING] == []

    @pytest.mark.parametrize("skipped", ["node_modules", "venv", "__pycache__", ".venv", ".git", ".hidden"])
    def test_the_skipped_folders_are_not_looked_into(self, tmp_path: Path, skipped: str) -> None:
        self._write(tmp_path / skipped, "pyproject.toml")
        assert PythonRecogniser().recognise(tmp_path) is None

    def test_a_skipped_folder_is_left_out_beside_a_project_folder(self, tmp_path: Path) -> None:
        self._write(tmp_path / "venv", "setup.py")
        self._write(tmp_path / "api", "setup.py")
        recognition = PythonRecogniser().recognise(tmp_path)
        assert recognition is not None
        assert recognition.folders == ["api"]

    def test_recognising_writes_nothing_and_gives_the_same_answer_twice(self, tmp_path: Path) -> None:
        self._write(tmp_path, "pyproject.toml", "[tool.uv]\n")
        self._write(tmp_path / "api", "requirements.txt", "requests\n")
        before = self._snapshot(tmp_path)
        recogniser = PythonRecogniser()
        assert recogniser.recognise(tmp_path) == recogniser.recognise(tmp_path)
        assert self._snapshot(tmp_path) == before
