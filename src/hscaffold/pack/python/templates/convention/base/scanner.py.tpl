from __future__ import annotations

import ast
from abc import ABC, abstractmethod
from pathlib import Path
from typing import ClassVar, FrozenSet, Iterator, List, Set, Tuple, Union

FunctionNode = Union[ast.FunctionDef, ast.AsyncFunctionDef]


class RuleScanner(ABC):
    """The base of every convention scanner: it reads the Python files of one project tree.

    A tree holds the packages below ``src/`` and the tests below ``tests/``. A scanner returns its breaches as
    ``path:line ...`` texts, sorted, so that a test asserts the list is empty. The tree is a parameter, so that a rule
    also runs on a small tree.
    """

    RULE: ClassVar[str]
    TITLE: ClassVar[str]
    SOURCE_FOLDER: ClassVar[str] = "src"
    TESTS_FOLDER: ClassVar[str] = "tests"
    FIXTURES_FOLDER: ClassVar[str] = "tests/convention/fixtures"
    SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset(
        {".git", ".venv", "node_modules", "__pycache__", ".mypy_cache", ".ruff_cache", ".pytest_cache", "dist", "build"}
    )
    FORCED_ANNOTATIONS: ClassVar[FrozenSet[str]] = frozenset({"__eq__", "__ne__"})

    def __init__(self, root: Path) -> None:
        self.root = root

    def _files(self, folder: str) -> List[Path]:
        base = self.root / folder
        if not base.is_dir():
            return []
        return sorted(
            path for path in base.rglob("*.py") if not self.SKIPPED_FOLDERS & set(path.relative_to(self.root).parts)
        )

    def source_files(self) -> List[Path]:
        return self._files(self.SOURCE_FOLDER)

    def test_files(self) -> List[Path]:
        return self._files(self.TESTS_FOLDER)

    def all_files(self) -> List[Path]:
        return sorted(set(self.source_files()) | set(self.test_files()))

    def parse(self, path: Path) -> ast.Module:
        return ast.parse(path.read_text(encoding="utf-8"))

    def relative(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def where(self, path: Path, line: int) -> str:
        return f"{self.relative(path)}:{line}"

    def base_names(self, node: ast.ClassDef) -> Set[str]:
        names: Set[str] = set()
        for base in node.bases:
            if isinstance(base, ast.Name):
                names.add(base.id)
            elif isinstance(base, ast.Attribute):
                names.add(base.attr)
        return names

    def name_of(self, node: ast.AST) -> str:
        """Return the simple name of a decorator or a base: a name, an attribute, a call or a subscript."""
        if isinstance(node, ast.Call):
            return self.name_of(node.func)
        if isinstance(node, ast.Subscript):
            return self.name_of(node.value)
        if isinstance(node, ast.Attribute):
            return node.attr
        if isinstance(node, ast.Name):
            return node.id
        return ""

    def top_classes(self, path: Path) -> List[ast.ClassDef]:
        return [node for node in self.parse(path).body if isinstance(node, ast.ClassDef)]

    def source_classes(self) -> List[Tuple[Path, ast.ClassDef]]:
        return [(path, node) for path in self.source_files() for node in self.top_classes(path)]

    def derived(self, classes: List[ast.ClassDef], roots: FrozenSet[str]) -> Set[str]:
        """Return the names of the classes whose base resolves, by name and transitively, to one of the roots."""
        names: Set[str] = set(roots)
        grown = True
        while grown:
            grown = False
            for node in classes:
                if node.name not in names and self.base_names(node) & names:
                    names.add(node.name)
                    grown = True
        return names - roots

    def functions(self, tree: ast.AST) -> Iterator[FunctionNode]:
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                yield node

    def signature_annotations(self, node: FunctionNode) -> List[ast.expr]:
        arguments = node.args
        every = [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs]
        every += [argument for argument in (arguments.vararg, arguments.kwarg) if argument]
        found = [argument.annotation for argument in every if argument.annotation]
        if node.returns:
            found.append(node.returns)
        return found

    def annotations(self, tree: ast.AST) -> Iterator[ast.expr]:
        """Yield every annotation of the signatures and annotated assignments of a tree."""
        for node in ast.walk(tree):
            if isinstance(node, ast.AnnAssign):
                yield node.annotation
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                yield from self.signature_annotations(node)

    def string_annotation(self, annotation: ast.expr) -> ast.expr:
        """Return the expression a string annotation holds, or the annotation itself."""
        if isinstance(annotation, ast.Constant) and isinstance(annotation.value, str):
            try:
                return ast.parse(annotation.value, mode="eval").body
            except SyntaxError:
                return annotation
        return annotation

    @abstractmethod
    def breaches(self) -> List[str]:
        """Return the breaches of the rule, sorted."""
