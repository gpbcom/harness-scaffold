from __future__ import annotations

# Standard library imports
import ast
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.plans.models.source_index import SourceIndex


class SourceImporters:
    """Read, with ``ast`` only, which files of ``src/`` and ``tests/`` import each public name of the tree.

    Attributes:
        ROOTS (Tuple[str, ...]): The folders read. A module of ``src/`` is named without that folder.
        SOURCE_ROOT (str): The folder left out of a module's name.
        PACKAGE_FILE (str): The file that names its folder's package.
        cache (Dict[Path, SourceIndex]): The trees already read, since one command checks a plan twice.
        logger (Logger): Logger instance.

    Notes:
        - A name is public when it has no leading underscore and is a class or a function at module level.
        - A name a package's ``__init__.py`` re-exports is followed to the module that defines it, so that
          ``from hscaffold.core.exception import SEError`` counts for the file that defines ``SEError``.
        - Only ``from <module> import <name>`` is read, the form the code base writes; a file that does not parse
          imports nothing and defines nothing. Only the statements at module level are walked, ``if`` and ``try``
          blocks included: imports are at the top of a file (AGENT.md, Imports).
    """

    ROOTS: ClassVar[Tuple[str, ...]] = ("src", "tests")
    SOURCE_ROOT: ClassVar[str] = "src"
    PACKAGE_FILE: ClassVar[str] = "__init__.py"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reading.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.cache: Dict[Path, SourceIndex] = {}
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _module_of(self, path: str) -> str:
        """Return the dotted module of a Python file.

        Args:
            path (str): The file, relative to the tree.

        Returns:
            str: The module, its package for an ``__init__.py``.
        """
        parts = list(Path(path).with_suffix("").parts)
        if parts and parts[0] == self.SOURCE_ROOT:
            parts = parts[1:]
        if parts and parts[-1] == "__init__":
            parts = parts[:-1]
        return ".".join(parts)

    def _trees(self, root: Path) -> Dict[str, ast.Module]:
        """Parse every Python file of the folders read.

        Args:
            root (Path): The tree.

        Returns:
            Dict[str, ast.Module]: Each parsed file, by its path relative to the tree.
        """
        trees: Dict[str, ast.Module] = {}
        for folder in self.ROOTS:
            for file in sorted((root / folder).rglob("*.py")):
                try:
                    tree = ast.parse(file.read_text(encoding="utf-8"))
                except (OSError, SyntaxError, ValueError) as error:
                    self.logger.debug("%s does not parse: %s.", file, type(error).__name__)
                    continue
                trees[file.relative_to(root).as_posix()] = tree
        self.logger.debug("Parsed %d files.", len(trees))
        return trees

    def _source_of(self, node: ast.ImportFrom, module: str, path: str) -> str:
        """Return the absolute module an import names.

        Args:
            node (ast.ImportFrom): The import.
            module (str): The module that writes it.
            path (str): Its file.

        Returns:
            str: The module imported from.
        """
        if not node.level:
            return node.module or ""
        parts = module.split(".")
        if not path.endswith(self.PACKAGE_FILE):
            parts = parts[:-1]
        parts = parts[: len(parts) - node.level + 1]
        self.logger.debug("Resolved a relative import of %s.", path)
        return ".".join([*parts, node.module] if node.module else parts)

    def _imports(self, body: List[ast.stmt]) -> List[ast.ImportFrom]:
        """Return the imports of a module's statements, those of its ``if`` and ``try`` blocks included.

        Args:
            body (List[ast.stmt]): The statements.

        Returns:
            List[ast.ImportFrom]: The ``from`` imports, in order.
        """
        found: List[ast.ImportFrom] = []
        for node in body:
            if isinstance(node, ast.ImportFrom):
                found.append(node)
            elif isinstance(node, ast.If):
                found += self._imports(node.body) + self._imports(node.orelse)
            elif isinstance(node, ast.Try):
                found += self._imports(node.body)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def origin(self, aliases: Dict[Tuple[str, str], Tuple[str, str]], name: Tuple[str, str]) -> Tuple[str, str]:
        """Follow a name through the re-exports of packages to the module that defines it.

        Args:
            aliases (Dict[Tuple[str, str], Tuple[str, str]]): Each re-exported name with where it comes from.
            name (Tuple[str, str]): A module and a name.

        Returns:
            Tuple[str, str]: The module and name it comes from.
        """
        seen: Set[Tuple[str, str]] = set()
        while name in aliases and name not in seen:
            seen.add(name)
            name = aliases[name]
        return name

    def read(self, root: Path) -> SourceIndex:
        """Read the public names of a tree and the files that import each.

        Args:
            root (Path): The tree.

        Returns:
            SourceIndex: The modules, their names, the re-exports and the importers.
        """
        if root in self.cache:
            return self.cache[root]
        trees = self._trees(root)
        files = {self._module_of(path): path for path in trees}
        defined: Dict[str, Set[str]] = {}
        aliases: Dict[Tuple[str, str], Tuple[str, str]] = {}
        imported: List[Tuple[str, Tuple[str, str]]] = []
        for path, tree in trees.items():
            module = self._module_of(path)
            defined[module] = {
                node.name
                for node in tree.body
                if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
                and not node.name.startswith("_")
            }
            for node in self._imports(tree.body):
                source = self._source_of(node, module, path)
                for alias in node.names:
                    imported.append((path, (source, alias.name)))
                    if path.endswith(self.PACKAGE_FILE):
                        aliases[(module, alias.asname or alias.name)] = (source, alias.name)
        importers: Dict[Tuple[str, str], Set[str]] = {}
        for path, name in imported:
            module, symbol = self.origin(aliases, name)
            if symbol in defined.get(module, set()) and files.get(module) != path:
                importers.setdefault((module, symbol), set()).add(path)
        self.logger.info("Read %d imported names in %d files.", len(importers), len(trees))
        self.cache[root] = SourceIndex(files, defined, aliases, importers)
        return self.cache[root]
