from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.importer import ImporterScanner
from hscaffold.extension.pack.python.importer.importer import PythonImporterScanner
from hscaffold.model.extension.pack.importer.importer import NameImporters


class TestPythonImporterScanner:
    @staticmethod
    def _write(root: Path, files: Dict[str, str]) -> None:
        for name, source in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(source, encoding="utf-8")

    @staticmethod
    def _named(name: str, file: str, importers: List[str]) -> NameImporters:
        return NameImporters(name=name, file=file, importers=importers)

    def test_it_is_the_importer_scanner_of_the_python_pack(self) -> None:
        scanner = PythonImporterScanner()
        assert isinstance(scanner, ImporterScanner)
        assert isinstance(scanner.logger, Logger)
        assert PythonImporterScanner.PACK_ID == "python"
        assert PythonImporterScanner.SOURCE_ROOT == "src"
        assert PythonImporterScanner.PACKAGE_FILE == "__init__.py"
        assert PythonImporterScanner.SKIPPED_FOLDERS == ("__pycache__", "build", "dist", "node_modules", "venv")

    @pytest.mark.parametrize(
        "definition", ["class Item:\n    pass\n", "def Item():\n    pass\n", "async def Item():\n    pass\n"]
    )
    def test_a_file_that_imports_a_name_is_listed(self, tmp_path: Path, definition: str) -> None:
        self._write(tmp_path, {"src/pkg/a.py": definition, "src/pkg/b.py": "from pkg.a import Item\n"})
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/a.py"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", ["src/pkg/b.py"])]

    def test_a_name_nobody_imports_has_no_importer(self, tmp_path: Path) -> None:
        self._write(tmp_path, {"src/pkg/a.py": "LIMIT = 3\n\n\nclass Item:\n    def run(self):\n        pass\n"})
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/a.py"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", [])]

    @pytest.mark.parametrize(
        ("importer", "source"),
        [
            ("src/pkg/b.py", "from .a import Item\n"),
            ("src/pkg/__init__.py", "from .a import Item\n"),
            ("src/pkg/sub/c.py", "from ..a import Item\n"),
            ("src/pkg/sub/__init__.py", "from ..a import Item\n"),
        ],
    )
    def test_a_relative_import_is_resolved(self, tmp_path: Path, importer: str, source: str) -> None:
        self._write(tmp_path, {"src/pkg/a.py": "class Item:\n    pass\n", importer: source})
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/a.py"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", [importer])]

    @pytest.mark.parametrize(
        "source",
        [
            "from typing import TYPE_CHECKING\nif TYPE_CHECKING:\n    from pkg.a import Item\n",
            "if False:\n    pass\nelse:\n    from pkg.a import Item\n",
            "try:\n    from pkg.a import Item\nexcept ImportError:\n    Item = None\n",
            "try:\n    import missing\nexcept ImportError:\n    from pkg.a import Item\n",
        ],
    )
    def test_an_import_inside_an_if_or_a_try_block_is_read(self, tmp_path: Path, source: str) -> None:
        self._write(tmp_path, {"src/pkg/a.py": "class Item:\n    pass\n", "src/pkg/b.py": source})
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/a.py"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", ["src/pkg/b.py"])]

    def test_an_import_inside_a_function_is_not_read(self, tmp_path: Path) -> None:
        source = "def build():\n    from pkg.a import Item\n    return Item\n"
        self._write(tmp_path, {"src/pkg/a.py": "class Item:\n    pass\n", "src/pkg/b.py": source})
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/a.py"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", [])]

    def test_an_import_through_a_package_counts_for_the_defining_file(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            {
                "src/pkg/__init__.py": "from pkg.sub import Item\n",
                "src/pkg/sub/__init__.py": "from .a import Item\n",
                "src/pkg/sub/a.py": "class Item:\n    pass\n",
                "src/pkg/user.py": "from pkg import Item\n",
            },
        )
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/"])
        importers = ["src/pkg/__init__.py", "src/pkg/sub/__init__.py", "src/pkg/user.py"]
        assert found == [self._named("pkg.sub.a.Item", "src/pkg/sub/a.py", importers)]

    def test_the_defining_file_is_never_its_own_importer(self, tmp_path: Path) -> None:
        source = "class Item:\n    pass\n\n\nif False:\n    from pkg.a import Item\n"
        self._write(tmp_path, {"src/pkg/a.py": source})
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/a.py"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", [])]

    def test_a_private_name_is_not_listed(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            {
                "src/pkg/a.py": "class _Hidden:\n    pass\n\n\ndef __helper():\n    pass\n",
                "src/pkg/b.py": "from pkg.a import _Hidden\n",
            },
        )
        assert PythonImporterScanner().importers(tmp_path, ["src/pkg/a.py"]) == []

    @pytest.mark.parametrize("content", [b"def broken(:\n    <<<\n", b"\x00\x01", b"\xff\xfe\xfa not text"])
    def test_a_file_that_cannot_be_parsed_is_skipped(self, tmp_path: Path, content: bytes) -> None:
        self._write(tmp_path, {"src/pkg/a.py": "class Item:\n    pass\n", "src/pkg/b.py": "from pkg.a import Item\n"})
        (tmp_path / "src/pkg/broken.py").write_bytes(content)
        found = PythonImporterScanner().importers(tmp_path, ["src/pkg/"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", ["src/pkg/b.py"])]

    @pytest.mark.parametrize("folder", [".venv", ".git", "__pycache__", "build", "dist", "node_modules", "venv"])
    def test_a_hidden_or_skipped_folder_is_not_read(self, tmp_path: Path, folder: str) -> None:
        self._write(
            tmp_path,
            {
                "src/pkg/a.py": "class Item:\n    pass\n",
                f"{folder}/copy.py": "from pkg.a import Item\n",
                f"src/pkg/{folder}/other.py": "class Other:\n    pass\n",
            },
        )
        found = PythonImporterScanner().importers(tmp_path, ["src/", f"{folder}/"])
        assert found == [self._named("pkg.a.Item", "src/pkg/a.py", [])]

    @pytest.mark.parametrize(
        ("paths", "names"),
        [
            (["src/pkg/"], ["pkg.a.First", "pkg.sub.b.Second"]),
            (["src/pkg/sub/"], ["pkg.sub.b.Second"]),
            (["src/pkg/a.py"], ["pkg.a.First"]),
            (["src/pkg/sub/b.py", "src/pkg/a.py"], ["pkg.a.First", "pkg.sub.b.Second"]),
            (["./src/pkg/a.py"], ["pkg.a.First"]),
            (["src\\pkg\\sub\\"], ["pkg.sub.b.Second"]),
            (["src/pkg"], []),
            (["src/pkg/su/"], []),
            ([], []),
        ],
    )
    def test_the_paths_select_the_names(self, tmp_path: Path, paths: List[str], names: List[str]) -> None:
        self._write(
            tmp_path,
            {"src/pkg/a.py": "class First:\n    pass\n", "src/pkg/sub/b.py": "class Second:\n    pass\n"},
        )
        assert [found.name for found in PythonImporterScanner().importers(tmp_path, paths)] == names

    def test_the_leading_src_folder_is_left_out_of_the_module_name(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            {
                "src/pkg/__init__.py": "class Root:\n    pass\n",
                "tests/x/helpers.py": "def build():\n    pass\n",
                "tests/x/test_a.py": "from pkg import Root\nfrom tests.x.helpers import build\n",
            },
        )
        found = PythonImporterScanner().importers(tmp_path, ["src/", "tests/"])
        assert found == [
            self._named("pkg.Root", "src/pkg/__init__.py", ["tests/x/test_a.py"]),
            self._named("tests.x.helpers.build", "tests/x/helpers.py", ["tests/x/test_a.py"]),
        ]

    def test_the_names_and_their_importers_are_sorted_posix_paths(self, tmp_path: Path) -> None:
        self._write(
            tmp_path,
            {
                "src/pkg/z.py": "class Zulu:\n    pass\n",
                "src/pkg/a.py": "class Mike:\n    pass\n\n\nclass Alpha:\n    pass\n",
                "tests/test_z.py": "from pkg.a import Alpha, Mike\n",
                "src/pkg/sub/user.py": "from pkg.a import Mike\nfrom pkg.a import Alpha as Other\n",
                "src/pkg/b.py": "from pkg.a import Alpha\nfrom pkg.a import Alpha\n",
            },
        )
        scanner = PythonImporterScanner()
        found = scanner.importers(tmp_path, ["src/pkg/z.py", "src/pkg/a.py"])
        assert found == [
            self._named("pkg.a.Alpha", "src/pkg/a.py", ["src/pkg/b.py", "src/pkg/sub/user.py", "tests/test_z.py"]),
            self._named("pkg.a.Mike", "src/pkg/a.py", ["src/pkg/sub/user.py", "tests/test_z.py"]),
            self._named("pkg.z.Zulu", "src/pkg/z.py", []),
        ]
        assert scanner.importers(tmp_path, ["src/pkg/a.py", "src/pkg/z.py"]) == found
