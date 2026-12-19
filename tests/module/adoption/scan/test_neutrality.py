from __future__ import annotations

# Standard library imports
import ast
from pathlib import Path
from typing import List, Set, Tuple

# First-party imports
from hscaffold.extension.registry.registry import Registry


class TestScanNeutrality:
    ADOPTION: Path = Path(__file__).resolve().parents[4] / "src" / "hscaffold" / "module" / "adoption"
    ORDINARY_WORDS: Set[str] = {"plain", "generic", "none"}

    def sources(self) -> List[Path]:
        return sorted(self.ADOPTION.rglob("*.py"))

    def registered(self) -> List[Tuple[str, str]]:
        registry = Registry()
        entries = [entry for kind in registry.kinds() for entry in registry.scan(kind)]
        return [(entry.name, entry.target) for entry in entries]

    def docstrings(self, tree: ast.AST) -> Set[int]:
        found: Set[int] = set()
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                first = node.body[0] if node.body else None
                if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant):
                    found.add(id(first.value))
        return found

    def literals(self, path: Path) -> Set[str]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        skipped = self.docstrings(tree)
        return {
            node.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in skipped
        }

    def imported(self, path: Path) -> Set[str]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        modules: Set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                modules.add(node.module)
                modules.update(f"{node.module}.{alias.name}" for alias in node.names)
        return modules

    def test_the_scan_has_files_to_read(self) -> None:
        names = [path.relative_to(self.ADOPTION).as_posix() for path in self.sources()]

        assert "scan/scan.py" in names

    def test_the_shipped_names_are_read_from_the_registry(self) -> None:
        names = {name for name, _ in self.registered()}

        assert {"github", "typescript"} <= names

    def test_no_file_holds_the_registered_name_of_a_pack_or_an_adapter_as_a_string(self) -> None:
        names = {name for name, _ in self.registered()} - self.ORDINARY_WORDS
        found: List[Tuple[str, str]] = []
        for path in self.sources():
            for literal in self.literals(path) & names:
                found.append((path.relative_to(self.ADOPTION).as_posix(), literal))

        assert found == []

    def test_no_file_imports_a_shipped_pack_or_adapter(self) -> None:
        folders = {target.split(":")[0].rpartition(".")[0] for _, target in self.registered()}
        found: List[Tuple[str, str]] = []
        for path in self.sources():
            for module in self.imported(path):
                for folder in folders:
                    if module == folder or module.startswith(f"{folder}."):
                        found.append((path.relative_to(self.ADOPTION).as_posix(), module))

        assert found == []
