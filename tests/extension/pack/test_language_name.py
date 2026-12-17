from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import List, Set


class TestLanguageName:
    ROOT = Path(__file__).resolve().parents[3]
    SOURCE = ROOT / "src" / "hscaffold"

    def language_names(self) -> Set[str]:
        return {
            folder.name
            for folder in (self.SOURCE / "extension" / "pack").iterdir()
            if (folder / "__init__.py").is_file()
        }

    def engine_files(self) -> List[Path]:
        packs = self.SOURCE / "extension" / "pack"
        files: List[Path] = []
        for path in sorted(self.SOURCE.rglob("*.py")):
            if path.is_relative_to(packs) and len(path.relative_to(packs).parts) > 1:
                continue
            files.append(path)
        return files

    def docstring_ids(self, tree: ast.AST) -> Set[int]:
        ids: Set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                first = node.body[0] if node.body else None
                if (
                    isinstance(first, ast.Expr)
                    and isinstance(first.value, ast.Constant)
                    and isinstance(first.value.value, str)
                ):
                    ids.add(id(first.value))
        return ids

    def identifier_names(self, node: ast.AST) -> List[str]:
        if isinstance(node, ast.Name):
            return [node.id]
        if isinstance(node, ast.Attribute):
            return [node.attr]
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            return [node.name]
        if isinstance(node, ast.arg):
            return [node.arg]
        if isinstance(node, ast.alias):
            return [part for part in (node.name, node.asname) if part]
        return []

    def scan(self, source: str, names: Set[str], label: str) -> List[str]:
        tree = ast.parse(source, filename=label)
        skipped = self.docstring_ids(tree)
        found: List[str] = []
        for node in ast.walk(tree):
            line = getattr(node, "lineno", 0)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skipped:
                for name in sorted(names):
                    if re.search(rf"\b{re.escape(name)}\b", node.value):
                        found.append(f"{label}:{line}: {name}")
            for identifier in self.identifier_names(node):
                words = set(re.split(r"[_.]", identifier))
                for name in sorted(names & words):
                    found.append(f"{label}:{line}: {name}")
        return found

    def test_the_language_names_are_found_in_the_repository(self) -> None:
        assert self.language_names()

    def test_the_pack_folders_are_left_out_of_the_files_scanned(self) -> None:
        files = self.engine_files()

        assert self.SOURCE / "extension" / "pack" / "__init__.py" in files
        assert not any(path.is_relative_to(self.SOURCE / "extension" / "pack" / "python") for path in files)

    def test_a_string_constant_holding_a_language_name_is_flagged(self) -> None:
        found = self.scan('x = "run python now"\n', {"python"}, "engine.py")

        assert found == ["engine.py:1: python"]

    def test_a_string_inside_an_f_string_is_flagged(self) -> None:
        found = self.scan('x = f"{y} typescript"\n', {"typescript"}, "engine.py")

        assert found == ["engine.py:1: typescript"]

    def test_an_identifier_with_a_language_word_is_flagged(self) -> None:
        found = self.scan("def load_python_pack() -> None:\n    return None\n", {"python"}, "engine.py")

        assert found == ["engine.py:1: python"]

    def test_a_name_inside_a_longer_word_is_not_flagged(self) -> None:
        assert self.scan('x = "pythonic"\n', {"python"}, "engine.py") == []

    def test_a_source_with_only_a_docstring_is_not_flagged(self) -> None:
        source = (
            '"""Python module."""\n\n\nclass A:\n    """Python class."""\n\n'
            '    def go(self) -> None:\n        """Run python."""\n'
        )

        assert self.scan(source, {"python"}, "engine.py") == []

    def test_the_engine_code_holds_no_language_name(self) -> None:
        names = self.language_names()
        found: List[str] = []
        for path in self.engine_files():
            label = str(path.relative_to(self.ROOT))
            found.extend(self.scan(path.read_text(encoding="utf-8"), names, label))
        assert found == []
