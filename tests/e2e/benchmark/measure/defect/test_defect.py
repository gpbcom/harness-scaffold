from __future__ import annotations

from pathlib import Path
from typing import Dict

from tests.e2e.benchmark.measure.defect.defect import DefectCount


class TestDefectCount:
    def folders(self, tmp_path: Path, files: Dict[str, str]) -> Dict[str, Path]:
        made = {name: tmp_path / name for name in ("acceptance", "project", "work")}
        for folder in made.values():
            folder.mkdir()
        for name, content in files.items():
            (made["acceptance"] / name).write_text(content, encoding="utf-8")
        return made

    def counted(self, made: Dict[str, Path]) -> int:
        return DefectCount(made["acceptance"]).count(made["project"], made["work"])

    def test_two_failing_tests_and_one_passing_test_count_two(self, tmp_path: Path) -> None:
        content = (
            "def test_one() -> None:\n    assert False\n\n\n"
            "def test_two() -> None:\n    assert False\n\n\n"
            "def test_three() -> None:\n    assert True\n"
        )
        made = self.folders(tmp_path, {"test-counts.py.txt": content})
        assert self.counted(made) == 2

    def test_a_test_importing_a_module_of_the_source_folder_passes(self, tmp_path: Path) -> None:
        content = "from shelf_of_books import SIZE\n\n\ndef test_size() -> None:\n    assert SIZE == 3\n"
        made = self.folders(tmp_path, {"test-size.py.txt": content})
        source = made["project"] / "src"
        source.mkdir()
        (source / "shelf_of_books.py").write_text("SIZE = 3\n", encoding="utf-8")
        assert self.counted(made) == 0

    def test_a_stored_file_is_run_under_its_python_name(self, tmp_path: Path) -> None:
        content = "def test_thing() -> None:\n    assert False\n"
        made = self.folders(tmp_path, {"test-a-thing.py.txt": content})
        assert self.counted(made) == 1
        assert (made["work"] / "test_a_thing.py").read_text(encoding="utf-8") == content

    def test_an_acceptance_file_with_a_syntax_error_still_counts_as_a_defect(self, tmp_path: Path) -> None:
        content = "def test_broken() -> None:\n    assert (\n"
        made = self.folders(tmp_path, {"test-broken.py.txt": content})
        assert self.counted(made) >= 1

    def test_with_no_report_every_acceptance_test_function_is_a_defect(self, tmp_path: Path) -> None:
        stopped = "import os\n\nos._exit(3)\n"
        content = "def test_one() -> None:\n    assert True\n\n\ndef test_two() -> None:\n    assert True\n"
        made = self.folders(tmp_path, {"conftest.py.txt": stopped, "test-pair.py.txt": content})
        assert self.counted(made) == 2
        assert not (made["work"] / "report.xml").exists()

    def test_the_work_folder_receives_the_report(self, tmp_path: Path) -> None:
        content = "def test_thing() -> None:\n    assert True\n"
        made = self.folders(tmp_path, {"test-thing.py.txt": content})
        assert self.counted(made) == 0
        assert (made["work"] / "report.xml").is_file()
