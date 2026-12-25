from __future__ import annotations

# Standard library imports
import ast
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_reader import PlanReader


class PinnedImports:
    """The imports of ``src/`` a worker's tests make that neither its tree nor the approved plan holds (TKT-3, TKT-4).

    Attributes:
        SOURCE (str): The folder of the source packages.
        TESTS (str): The folder of the tests.
        PINNING_FIELDS (Tuple[str, ...]): The fields of a task that pin an interface.
        FILES (str): The field of a task's files.
        reader (PlanReader): Reads the task graph of ``PLAN.md``.
        logger (Logger): Logger instance.

    Notes:
        - **Tests use only the interface the approved plan pins** (L-184): in T9.13 a test-writer imported a
          dataclass interface the plan did not state, and the implementers had to follow it. A name is pinned when it
          is in the worker's tree (``origin/develop``, the earlier waves, its own files), or when the ``interface``
          or ``brief`` of a task of the ticket's ``PLAN.md`` writes it, and its module, dotted or as a path (or a
          task's files list that path).
        - Only the imports are read, from ``src/`` packages (``src/<package>/``). A method a test calls on an
          imported class is not: telling it from a helper's without running the code would refuse sound tests. The
          reviewer checks those (``.claude/agents/reviewer.md``).
        - A worker of no ticket, a plan that cannot be read, and a test that does not parse are not checked: the
          collection and ``check_plan.py`` report those.
    """

    SOURCE: ClassVar[str] = "src"
    TESTS: ClassVar[str] = "tests/"
    PINNING_FIELDS: ClassVar[Tuple[str, ...]] = ("interface", "brief")
    FILES: ClassVar[str] = "files"

    def __init__(self, reader: Optional[PlanReader] = None, logger: Optional[Logger] = None) -> None:
        """Create the check.

        Args:
            reader (Optional[PlanReader]): Reads the task graph. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.reader = reader if reader else PlanReader()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _pinning(self, plan: Path) -> Optional[Tuple[str, Set[str]]]:
        """Return the text that pins the plan's interfaces, and the files of its tasks.

        Args:
            plan (Path): The ticket's ``PLAN.md``, in the worker's tree.

        Returns:
            Optional[Tuple[str, Set[str]]]: The ``interface`` and ``brief`` of every task, joined, and every file a
            task lists, or ``None`` when there is no plan to read.
        """
        if not plan.is_file():
            self.logger.debug("No plan at %s: the imports are not checked.", plan)
            return None
        try:
            graph = self.reader.read_graph(plan.read_text(encoding="utf-8"))[1]
        except SEPlanError as error:
            self.logger.info("The plan %s cannot be read (%s): the imports are not checked.", plan, error)
            return None
        texts: List[str] = []
        files: Set[str] = set()
        for task in graph:
            for key in self.PINNING_FIELDS:
                value = task.get(key)
                texts.append(value if isinstance(value, str) else json.dumps(value))
            listed = task.get(self.FILES)
            if isinstance(listed, list):
                files.update(str(name) for name in listed)
        return "\n".join(texts), files

    def _module_path(self, top: Path, module: str) -> Optional[Path]:
        """Return the file or package folder of a source module in the worker's tree.

        Args:
            top (Path): The worker's worktree.
            module (str): The dotted module.

        Returns:
            Optional[Path]: Its ``.py`` file, its package folder, or ``None`` when the tree holds neither.
        """
        base = top / self.SOURCE / Path(*module.split("."))
        if base.with_suffix(".py").is_file():
            return base.with_suffix(".py")
        return base if base.is_dir() else None

    def _defined(self, path: Path) -> Set[str]:
        """Return the names a module defines or imports at its top level.

        Args:
            path (Path): The module's file, or its package folder.

        Returns:
            Set[str]: The names, none when it cannot be parsed.
        """
        source = path / "__init__.py" if path.is_dir() else path
        if not source.is_file():
            return set()
        try:
            tree = ast.parse(source.read_text(encoding="utf-8"))
        except (SyntaxError, UnicodeDecodeError, ValueError):
            self.logger.debug("%s does not parse: it defines nothing known.", source)
            return set()
        names: Set[str] = set()
        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                names.add(node.name)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                names.update((alias.asname or alias.name).split(".")[0] for alias in node.names)
            elif isinstance(node, (ast.Assign, ast.AnnAssign)):
                targets = node.targets if isinstance(node, ast.Assign) else [node.target]
                names.update(target.id for target in targets if isinstance(target, ast.Name))
        return names

    def _in_tree(self, top: Path, module: str, name: Optional[str]) -> bool:
        """Return whether the worker's tree holds a module, and the name imported from it.

        Args:
            top (Path): The worker's worktree.
            module (str): The dotted module.
            name (Optional[str]): The name imported from it, ``None`` for an import of the module itself.

        Returns:
            bool: Whether both are there, the name as a definition of the module or as a module below it.
        """
        path = self._module_path(top, module)
        if path is None:
            return False
        if name is None:
            return True
        return name in self._defined(path) or self._module_path(top, f"{module}.{name}") is not None

    def _pinned(self, module: str, name: Optional[str], text: str, files: Set[str]) -> bool:
        """Return whether the plan pins a module, and the name imported from it.

        Args:
            module (str): The dotted module.
            name (Optional[str]): The name imported from it, ``None`` for an import of the module itself.
            text (str): The ``interface`` and ``brief`` of every task.
            files (Set[str]): Every file a task lists.

        Returns:
            bool: Whether the plan writes the module, dotted or as a path, and the name as a word.
        """
        relative = "/".join(module.split("."))
        paths = (f"{relative}.py", f"{relative}/")
        written = module in text or any(path in text or any(path in entry for entry in files) for path in paths)
        return written and (name is None or re.search(rf"\b{re.escape(name)}\b", text) is not None)

    def _imports(self, source: str, packages: Set[str]) -> List[Tuple[str, Optional[str]]]:
        """Return the imports of the source packages a test makes, each module with the name it imports.

        Args:
            source (str): The test file.
            packages (Set[str]): The names of the source packages.

        Returns:
            List[Tuple[str, Optional[str]]]: Each module with a name imported from it, or ``None`` for the module.
        """
        try:
            tree = ast.parse(source)
        except (SyntaxError, ValueError):
            self.logger.debug("A test does not parse: its imports are left to the collection.")
            return []
        found: List[Tuple[str, Optional[str]]] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and not node.level and node.module:
                if node.module.split(".")[0] in packages:
                    found.extend((node.module, alias.name) for alias in node.names if alias.name != "*")
            elif isinstance(node, ast.Import):
                found.extend((alias.name, None) for alias in node.names if alias.name.split(".")[0] in packages)
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self, top: Path, ticket: str, own: List[str]) -> List[Tuple[str, str]]:
        """Return the worker's tests that import from ``src/`` a name neither its tree nor the plan holds.

        Args:
            top (Path): The worker's worktree.
            ticket (str): The worker's ticket.
            own (List[str]): The worker's own files.

        Returns:
            List[Tuple[str, str]]: Each such test, with the problem.
        """
        tests = [
            name for name in own if name.startswith(self.TESTS) and name.endswith(".py") and (top / name).is_file()
        ]
        if not ticket or not tests:
            return []
        plan = top / "docs" / "tickets" / ticket / "PLAN.md"
        pinning = self._pinning(plan)
        source = top / self.SOURCE
        if pinning is None or not source.is_dir():
            return []
        text, files = pinning
        packages = {folder.name for folder in source.iterdir() if folder.is_dir()}
        found: List[Tuple[str, str]] = []
        for test in sorted(tests):
            for module, name in self._imports((top / test).read_text(encoding="utf-8"), packages):
                if self._in_tree(top, module, name) or self._pinned(module, name, text, files):
                    continue
                what = f"{name} from {module}" if name else module
                text_of = (
                    f"{test} imports {what}, which neither the tree nor the interface or brief of a task of {plan.name} holds. "  # noqa: E501
                    "Tests use only the interface the approved plan pins (TKT-3, TKT-4). "
                    "Import what the plan pins, or report the task as blocked with the name in blocked_by (TKT-19)."
                )
                found.append((test, text_of))
        self.logger.debug("%d imports of the worker's tests are pinned by nothing.", len(found))
        return found
