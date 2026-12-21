from __future__ import annotations

import ast
from pathlib import Path
from typing import List, Set

import hscaffold
from hscaffold.module.document.icon.icon import DocumentIcons

SOURCE = Path(hscaffold.__file__).parent


class TestNoIconInSource:
    def _docstrings(self, tree: ast.AST) -> Set[int]:
        found: Set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                body = node.body
                if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                    found.add(id(body[0].value))
        return found

    def _strings_with_icons(self, root: Path, icons: List[str]) -> List[str]:
        found: List[str] = []
        for path in sorted(root.rglob("*.py")):
            relative = path.relative_to(root)
            if relative.parts[:2] == ("core", "terminal"):
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            docstrings = self._docstrings(tree)
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
                    found += [f"{relative}: {icon}" for icon in icons if icon in node.value]
        return found

    def test_no_template_holds_an_icon_of_the_list(self) -> None:
        icons = DocumentIcons().every_icon()
        found: List[str] = []
        for path in sorted((SOURCE / "conf" / "templates").rglob("*")):
            if path.is_file():
                text = path.read_text(encoding="utf-8")
                found += [f"{path.name}: {icon}" for icon in icons if icon in text]
        assert found == []

    def test_no_string_constant_of_the_source_holds_an_icon_of_the_list(self) -> None:
        assert self._strings_with_icons(SOURCE, DocumentIcons().every_icon()) == []

    def test_the_scan_finds_a_planted_icon(self, tmp_path: Path) -> None:
        (tmp_path / "planted.py").write_text('NAME = "to do \u2705"\n', encoding="utf-8")
        assert self._strings_with_icons(tmp_path, ["\u2705"]) == ["planted.py: \u2705"]

    def test_the_scan_skips_the_terminal_folder_and_docstrings(self, tmp_path: Path) -> None:
        (tmp_path / "core" / "terminal").mkdir(parents=True)
        (tmp_path / "core" / "terminal" / "glyph.py").write_text('SIGN = "\u2705"\n', encoding="utf-8")
        (tmp_path / "doc.py").write_text('"""A \u2705 module."""\n', encoding="utf-8")
        assert self._strings_with_icons(tmp_path, ["\u2705"]) == []
