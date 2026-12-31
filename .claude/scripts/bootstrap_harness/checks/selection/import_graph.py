from __future__ import annotations

# Standard library imports
import ast
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple


class ImportGraph:
    """The static imports of a tree's Python files, read with ``ast``: which files import each module.

    Attributes:
        MODULE_ROOTS (Tuple[str, ...]): The folders a file's module is named from, the first that holds it winning:
            the harness's and CI's scripts, ``src/``, then the repository root, as pytest's ``pythonpath`` and mypy's
            ``mypy_path`` name them.
        SCANNED (Tuple[str, ...]): The folders whose Python files are read.
        SKIPPED_PARTS (Tuple[str, ...]): The folders never read: environments, caches and dependencies.
        root (Path): The tree read.
        modules (Dict[str, str]): Each module's file, by the module's dotted name.
        importers (Dict[str, Set[str]]): The files that import each dotted name, whether a module of the tree or not.
        unreadable (List[str]): The files that do not parse, whose imports are unknown.
        logger (Logger): Logger instance.

    Notes:
        - An import is read wherever it is in a file, so a command file's import under ``if __name__`` counts.
        - ``from a.b import c`` imports ``a.b`` and, when it is a module, ``a.b.c``; both names are recorded, so that
          the importers of a module that is gone (a deleted file) are still found by its name.
        - Nothing is run or imported: a dynamic import (``importlib``, a script started as a child process) is not
          seen, which is why the selection keeps the convention tests and a last full run (TKT-6).
    """

    MODULE_ROOTS: ClassVar[Tuple[str, ...]] = (".claude/scripts/", ".github/scripts/", "src/", "")
    SCANNED: ClassVar[Tuple[str, ...]] = ("src", "tests", "packaging", ".claude", ".github")
    SKIPPED_PARTS: ClassVar[Tuple[str, ...]] = (".venv", "node_modules", "__pycache__", ".git", ".graphify")

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the graph of a tree, read at once.

        Args:
            root (Path): The tree.
            logger (Optional[Logger]): Logger instance.
        """
        self.root = root
        self.modules: Dict[str, str] = {}
        self.importers: Dict[str, Set[str]] = {}
        self.unreadable: List[str] = []
        self.logger = logger if logger else getLogger(__name__)
        self._read()

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self) -> List[str]:
        """Return the Python files of the scanned folders, from the root of the tree.

        Returns:
            List[str]: The files, sorted, in POSIX form.
        """
        found: List[str] = []
        for folder in self.SCANNED:
            base = self.root / folder
            if not base.is_dir():
                continue
            for path in base.rglob("*.py"):
                relative = path.relative_to(self.root)
                if not any(part in self.SKIPPED_PARTS for part in relative.parts):
                    found.append(relative.as_posix())
        self.logger.debug("Found %d Python files to read for imports.", len(found))
        return sorted(found)

    def _imported(self, tree: ast.Module, module: str, package: bool) -> Set[str]:
        """Return every dotted name a file imports.

        Args:
            tree (ast.Module): The file, parsed.
            module (str): The file's own module name.
            package (bool): Whether the file is a package's ``__init__.py``.

        Returns:
            Set[str]: The names, relative imports resolved from the file's package.
        """
        names: Set[str] = set()
        here = module.split(".") if package else module.split(".")[:-1]
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    kept = here[: len(here) - (node.level - 1)] if node.level > 1 else here
                    base = ".".join([*kept, *([base] if base else [])])
                if base:
                    names.add(base)
                names.update(
                    f"{base}.{alias.name}" if base else alias.name for alias in node.names if alias.name != "*"
                )
        return names

    def _read(self) -> None:
        """Read every scanned file and record what it imports."""
        for name in self._files():
            module = self.module_of(name)
            self.modules[module] = name
            try:
                tree = ast.parse((self.root / name).read_bytes(), filename=name)
            except (SyntaxError, ValueError, OSError) as error:
                self.logger.warning("%s cannot be read for its imports: %s.", name, type(error).__name__)
                self.unreadable.append(name)
                continue
            for imported in self._imported(tree, module, name.endswith("/__init__.py")):
                self.importers.setdefault(imported, set()).add(name)
        self.logger.info("Read the imports of %d Python files.", len(self.modules))

    ############################
    # Publicly Exposed Methods #
    ############################

    def module_of(self, name: str) -> str:
        """Return the dotted module name of a Python file, from the first of ``MODULE_ROOTS`` that holds it.

        Args:
            name (str): The file, from the root of the tree.

        Returns:
            str: The module name: ``hscaffold.core.config`` for ``src/hscaffold/core/config/__init__.py``.
        """
        prefix = next(root for root in self.MODULE_ROOTS if name.startswith(root))
        stem = name[len(prefix) :].removesuffix(".py").removesuffix("/__init__")
        return stem.replace("/", ".")

    def importers_of(self, name: str) -> Set[str]:
        """Return the files that import a file's module, directly.

        Args:
            name (str): The file, from the root of the tree, present or deleted.

        Returns:
            Set[str]: The importing files, the file itself left out.
        """
        found = set(self.importers.get(self.module_of(name), set())) - {name}
        self.logger.debug("%s is imported by %d files.", name, len(found))
        return found
