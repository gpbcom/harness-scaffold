from __future__ import annotations

import ast
from abc import ABC, abstractmethod
from pathlib import Path
from typing import FrozenSet, Iterator, List, Set, Tuple, Union

from tests.convention.base.class_index import ClassIndex, ClassSite
from tests.convention.helpers import PACKAGING_FOLDER, SKIPPED_FOLDERS, SOURCE_FOLDER, TESTS_FOLDER

FunctionNode = Union[ast.FunctionDef, ast.AsyncFunctionDef]


class RuleScanner(ABC):
    """The base of every convention scanner: it reads the Python files of one repository tree.

    A tree holds ``src/hscaffold/``, ``packaging/`` and ``tests/``. A scanner returns its breaches as
    ``path:line ...`` texts, sorted, so that a test asserts the list is empty. The tree is a parameter, so that a rule
    also runs on a small tree.
    """

    def __init__(self, root: Path) -> None:
        self.root = root

    def _files(self, folder: str) -> List[Path]:
        base = self.root / folder
        if not base.is_dir():
            return []
        return sorted(
            path for path in base.rglob("*.py") if not SKIPPED_FOLDERS & set(path.relative_to(self.root).parts)
        )

    def source_files(self) -> List[Path]:
        return self._files(SOURCE_FOLDER)

    def packaging_files(self) -> List[Path]:
        return self._files(PACKAGING_FOLDER)

    def test_files(self) -> List[Path]:
        return self._files(TESTS_FOLDER)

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

    def derived(self, classes: List[Tuple[Path, ast.ClassDef]], roots: FrozenSet[str]) -> Set[ClassSite]:
        """Return the classes, as (file, name), whose own bases resolve, transitively, to one of the roots.

        Each class is known by its own definition (``ClassIndex``), never by its bare name, so that a class that only
        shares its name with a derived one is not taken for it.
        """
        return ClassIndex(self.root, classes).derived(roots)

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
