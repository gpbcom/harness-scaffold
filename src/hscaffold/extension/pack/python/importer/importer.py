from __future__ import annotations

# Standard library imports
import ast
import os
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Sequence, Set, Tuple

# First-party imports
from hscaffold.extension.pack.importer import ImporterScanner
from hscaffold.model.extension.pack.importer.importer import NameImporters


class PythonImporterScanner(ImporterScanner):
    """List, with ``ast`` only, the files of a tree that import each public name of some of its files.

    Attributes:
        PACK_ID (ClassVar[str]): The id of the pack, ``python``.
        SOURCE_ROOT (ClassVar[str]): The leading folder left out of a module's name.
        PACKAGE_FILE (ClassVar[str]): The file that names its folder's package.
        SKIPPED_FOLDERS (ClassVar[Tuple[str, ...]]): The folders not read, with every hidden one.
        logger (Logger): Logger of the scanner.

    Notes:
        - A name is public when it has no leading underscore and is a class or a function at module level.
        - Only ``from <module> import <name>`` is read, among the module-level statements and their ``if`` and
          ``try`` blocks. A name a package's ``__init__.py`` re-exports is followed to where it is defined.
        - A file that cannot be read or parsed defines and imports nothing.
        - A name whose dotted form is no ``NameImporters`` name, such as one of a file of a hyphenated folder,
          cannot be imported by that form and is not listed.
        - When two files have the same module name, each is listed with the importers of that module.
    """

    PACK_ID: ClassVar[str] = "python"
    SOURCE_ROOT: ClassVar[str] = "src"
    PACKAGE_FILE: ClassVar[str] = "__init__.py"
    SKIPPED_FOLDERS: ClassVar[Tuple[str, ...]] = ("__pycache__", "build", "dist", "node_modules", "venv")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the scanner.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _trees(self, root: Path) -> Dict[str, ast.Module]:
        """Parse every Python file of the tree, outside the hidden and skipped folders.

        Args:
            root (Path): The tree.

        Returns:
            Dict[str, ast.Module]: Each parsed file, by its POSIX path relative to the tree, in path order.
        """
        paths: List[str] = []
        for folder, folders, files in os.walk(root):
            folders[:] = [name for name in folders if not name.startswith(".") and name not in self.SKIPPED_FOLDERS]
            relative = Path(folder).relative_to(root)
            paths.extend((relative / name).as_posix() for name in files if name.endswith(".py"))
        trees: Dict[str, ast.Module] = {}
        for path in sorted(paths):
            file = root / path
            if "\\" in path or not file.is_file():
                self.logger.debug("Skipped %s, no file a listing can name.", path)
                continue
            try:
                trees[path] = ast.parse(file.read_bytes())
            except (OSError, SyntaxError, ValueError, RecursionError) as error:
                self.logger.debug("Could not read %s: %s.", path, type(error).__name__)
        self.logger.debug("Parsed %d files.", len(trees))
        return trees

    def _module_of(self, path: str) -> str:
        """Return the dotted module of a Python file.

        Args:
            path (str): The file, relative to the tree.

        Returns:
            str: The module, its package for an ``__init__.py``.

        Notes:
            - Runs for every event: the names listed are logged by ``importers``.
        """
        parts = list(PurePosixPath(path).with_suffix("").parts)
        if parts and parts[0] == self.SOURCE_ROOT:
            parts = parts[1:]
        if parts and parts[-1] == "__init__":
            parts = parts[:-1]
        return ".".join(parts)

    def _imports(self, body: Sequence[ast.stmt]) -> List[ast.ImportFrom]:
        """Return the imports of some statements, those of their ``if`` and ``try`` blocks included.

        Args:
            body (Sequence[ast.stmt]): The statements.

        Returns:
            List[ast.ImportFrom]: The ``from`` imports, in order.

        Notes:
            - Runs for every event: the names listed are logged by ``importers``.
        """
        found: List[ast.ImportFrom] = []
        for node in body:
            if isinstance(node, ast.ImportFrom):
                found.append(node)
            elif isinstance(node, ast.If):
                found.extend(self._imports([*node.body, *node.orelse]))
            elif isinstance(node, (ast.Try, ast.TryStar)):
                handled = [statement for handler in node.handlers for statement in handler.body]
                found.extend(self._imports([*node.body, *handled, *node.orelse, *node.finalbody]))
        return found

    def _source_of(self, node: ast.ImportFrom, path: str) -> str:
        """Return the absolute module an import names.

        Args:
            node (ast.ImportFrom): The import.
            path (str): The file that writes it.

        Returns:
            str: The module imported from, empty for a relative import that leaves the tree.

        Notes:
            - Runs for every event: the names listed are logged by ``importers``.
        """
        if not node.level:
            return node.module or ""
        parts = self._module_of(path).split(".")
        if PurePosixPath(path).name != self.PACKAGE_FILE:
            parts = parts[:-1]
        kept = len(parts) - node.level + 1
        if kept < 0:
            return ""
        parts = parts[:kept]
        return ".".join([*parts, node.module] if node.module else parts)

    def _importers_of(self, trees: Dict[str, ast.Module]) -> Dict[Tuple[str, str], Set[str]]:
        """Find the files that import each name, under the module that defines it.

        Args:
            trees (Dict[str, ast.Module]): Each parsed file, by its path.

        Returns:
            Dict[Tuple[str, str], Set[str]]: The importing files of each module and name.
        """
        aliases: Dict[Tuple[str, str], Tuple[str, str]] = {}
        imported: List[Tuple[str, Tuple[str, str]]] = []
        for path, tree in trees.items():
            for node in self._imports(tree.body):
                source = self._source_of(node, path)
                for alias in node.names:
                    imported.append((path, (source, alias.name)))
                    if PurePosixPath(path).name == self.PACKAGE_FILE:
                        aliases[(self._module_of(path), alias.asname or alias.name)] = (source, alias.name)
        importers: Dict[Tuple[str, str], Set[str]] = {}
        for path, name in imported:
            seen: Set[Tuple[str, str]] = set()
            while name in aliases and name not in seen:
                seen.add(name)
                name = aliases[name]
            importers.setdefault(name, set()).add(path)
        self.logger.debug("Found importers of %d names.", len(importers))
        return importers

    def _is_held(self, file: str, paths: Sequence[str]) -> bool:
        """Tell whether one of the paths holds a file.

        Args:
            file (str): The file, a POSIX path relative to the tree.
            paths (Sequence[str]): Files, and folders ending with ``/``.

        Returns:
            bool: ``True`` when a path is the file or a folder above it.

        Notes:
            - Runs for every event: the names listed are logged by ``importers``.
        """
        for path in paths:
            entry = path.replace("\\", "/")
            bare = entry.removeprefix("./")
            if file == bare or (entry.endswith("/") and file.startswith(bare)):
                return True
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    def importers(self, root: Path, paths: Sequence[str]) -> List[NameImporters]:
        """List each public name defined in a file held by one of the paths, with the files that import it.

        Args:
            root (Path): The tree whose files are read for imports.
            paths (Sequence[str]): The files, and folders ending with ``/``, whose names are listed.

        Returns:
            List[NameImporters]: The names and their importers, sorted by name, the paths relative to the tree.
        """
        trees = self._trees(root)
        importers = self._importers_of(trees)
        found: Dict[Tuple[str, str], NameImporters] = {}
        for file, tree in trees.items():
            if not self._is_held(file, paths):
                continue
            module = self._module_of(file)
            for node in tree.body:
                if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                name = f"{module}.{node.name}"
                if node.name.startswith("_") or not re.fullmatch(NameImporters.NAME_PATTERN, name):
                    self.logger.debug("Left %s of %s out.", node.name, file)
                    continue
                users = sorted(importers.get((module, node.name), set()) - {file})
                found[(name, file)] = NameImporters(name=name, file=file, importers=users)
        self.logger.info("Listed the importers of %d names in %d files.", len(found), len(trees))
        return [found[key] for key in sorted(found)]
