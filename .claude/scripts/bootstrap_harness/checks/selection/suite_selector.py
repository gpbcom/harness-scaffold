from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.checks.models.suite_selection import SuiteSelection
from bootstrap_harness.checks.selection.import_graph import ImportGraph
from bootstrap_harness.checks.selection.suite_mode import SuiteMode
from bootstrap_harness.models.json_types import JsonTypes


class SuiteSelector:
    """The choice of the tests a verify round runs: only what the files changed since the last full run reach (TKT-6).

    Attributes:
        FALLBACK_ROOTS (Tuple[str, ...]): The paths whose change runs the whole suite: the workspace, the engine's
            ``core/`` and ``conf/``, and the checks' own code.
        CONFTEST (str): The name of pytest's fixture files, whose change runs the whole suite.
        ENGINE_SOURCE (str): The engine package, whose tests mirror it folder by folder under ``ENGINE_TESTS``.
        ENGINE_TESTS (str): The repository's tests.
        PACKAGING (str): The packaging scripts, whose tests are ``PACKAGING_TESTS``.
        PACKAGING_TESTS (str): The tests of the packaging scripts.
        ALWAYS (Tuple[str, ...]): The tests every selection of the engine job runs: the rules of ``AGENT.md`` and of
            the repository's layout, which read the whole tree.
        HARNESS_SOURCES (Tuple[str, ...]): The folders of the harness and of CI's scripts.
        HARNESS_TESTS (Tuple[str, ...]): The tests of the harness and of CI's scripts.
        HARNESS_PACKAGES (Tuple[str, ...]): The packages of the harness and of CI's scripts, whose files are named
            by their importers, never by their path.
        HARNESS_WATCHED (Tuple[str, ...]): The files whose change turns CI's harness job on, a folder ending in
            ``/``, as the scope step of ``.github/workflows/ci.yml`` lists them; ``ENFORCEMENT``'s paths are watched
            too. Keep it in step with that step.
        ENFORCEMENT (str): The enforcers of the rules (TKT-22), each of whose ``path`` CI's harness job watches.
        TEST_FILE (re.Pattern[str]): A pytest test module.
        DEEPER (Dict[str, int]): The folders whose packages sit deeper than ``<layer>/<feature>`` (``AGENT.md``,
            "Entity folders"), with their depth.
        logger (Logger): Logger instance.

    Notes:
        - **The selection of the engine job** is, for each changed file and each file that failed since the last
          full run: the test folder that mirrors its folder (``tests/<path>`` for ``src/hscaffold/<path>/``), the
          test file itself for a test, its folder for a test helper, and the same for every file that imports it,
          through the package ``__init__.py`` files and test helpers that pass it on (a package's ``__init__.py``
          adds its importers, not its own mirror, which is its whole feature). ``ALWAYS`` runs too: the convention
          tests, and the layout tests, which run the commands of the manual as child processes no import shows.
        - **The selection of the harness job** is, for each changed file CI's harness job watches (``watched``),
          every test of ``HARNESS_TESTS`` that imports it, directly or not, or that names it or a command file that
          imports it; such a file no test reaches selects the whole harness job.
        - **A root file CI's harness job watches is judged as harness code is** (L-216): ``AGENT.md``, ``CLAUDE.md``,
          ``README.md``, ``.gitignore``, ``.githooks/``, ``.vscode/``, ``docs/harness/``, ``tests/convention/`` and
          every enforcer of ``ENFORCEMENT``. Judged only as the engine's, a ticket that grew ``AGENT.md`` selected no
          test of the harness job, its checks passed, and CI's harness job failed on the byte budget of TKT-22.
        - mypy checks the changed engine files and the files that import them, so that a signature changed under a
          caller fails on the caller.
        - **A fallback root, a file that does not parse, or no list of changed files runs the whole suite**, and the
          selection says why. A changed module whose importers span more than one package is ``wide``: the workflow
          makes one more full run before the person's code review (TKT-6).
    """

    FALLBACK_ROOTS: ClassVar[Tuple[str, ...]] = (
        "pyproject.toml",
        "uv.lock",
        "src/hscaffold/core/",
        "src/hscaffold/conf/",
        ".claude/scripts/bootstrap_harness/checks/",
        ".claude/scripts/tickets/checks.py",
    )
    CONFTEST: ClassVar[str] = "conftest.py"
    ENGINE_SOURCE: ClassVar[str] = "src/hscaffold/"
    ENGINE_TESTS: ClassVar[str] = "tests"
    PACKAGING: ClassVar[str] = "packaging/"
    PACKAGING_TESTS: ClassVar[str] = "tests/packaging"
    ALWAYS: ClassVar[Tuple[str, ...]] = ("tests/convention", "tests/layout")
    HARNESS_SOURCES: ClassVar[Tuple[str, ...]] = (".claude/", ".github/")
    HARNESS_TESTS: ClassVar[Tuple[str, ...]] = ("tests/harness", "tests/ci")
    HARNESS_PACKAGES: ClassVar[Tuple[str, ...]] = (
        ".claude/scripts/bootstrap_harness/",
        ".github/scripts/bootstrap_ci/",
    )
    HARNESS_WATCHED: ClassVar[Tuple[str, ...]] = (
        ".claude/",
        ".github/",
        ".githooks/",
        ".vscode/",
        ".gitignore",
        "tests/harness/",
        "tests/ci/",
        "tests/convention/",
        "docs/harness/",
        "AGENT.md",
        "CLAUDE.md",
        "README.md",
        "pyproject.toml",
        "uv.lock",
    )
    ENFORCEMENT: ClassVar[str] = ".claude/rules/enforcement.json"
    TEST_FILE: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)test_[^/]*\.py$")
    DEEPER: ClassVar[Dict[str, int]] = {"model": 3, "extension/pack": 3, "extension/adapter": 4}

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the selector.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _fallback(self, files: List[str]) -> str:
        """Return why a list of changed files calls for the whole suite, or nothing.

        Args:
            files (List[str]): The files changed since the last full run, and those that failed since it.

        Returns:
            str: The reason, naming the first root met, or ``""``.
        """
        for name in files:
            root = next((root for root in self.FALLBACK_ROOTS if name == root or name.startswith(root)), "")
            if root:
                self.logger.info("%s is under the fallback root %s: the whole suite runs.", name, root)
                return f"{name} changed, under {root}, which every test may depend on"
            if PurePosixPath(name).name == self.CONFTEST:
                self.logger.info("The fixtures of %s changed: the whole suite runs.", name)
                return f"{name} changed: pytest's fixtures reach every test below it"
        return ""

    def _harness(self, name: str) -> bool:
        """Tell whether a file is the harness's or CI's code, or their tests.

        Args:
            name (str): The file.

        Returns:
            bool: True under ``HARNESS_SOURCES`` or ``HARNESS_TESTS``.
        """
        return name.startswith(self.HARNESS_SOURCES) or any(
            name.startswith(f"{folder}/") for folder in self.HARNESS_TESTS
        )

    def _paths_in(self, value: JsonTypes.Value) -> Set[str]:
        """Return every ``path`` of a JSON value, at any depth, as CI's ``jq '.. | objects | .path?'`` does.

        Args:
            value (JsonTypes.Value): A value read from ``ENFORCEMENT``.

        Returns:
            Set[str]: The strings held under a ``path`` key.
        """
        found: Set[str] = set()
        todo: List[JsonTypes.Value] = [value]
        while todo:
            item = todo.pop()
            if isinstance(item, dict):
                path = item.get("path")
                if isinstance(path, str):
                    found.add(path)
                todo.extend(item.values())
            elif isinstance(item, list):
                todo.extend(item)
        self.logger.debug("Found %d paths in the enforcers.", len(found))
        return found

    def _enforcers(self, root: Path) -> Set[str]:
        """Return the paths of ``ENFORCEMENT``, each of which CI's harness job watches.

        Args:
            root (Path): The tree.

        Returns:
            Set[str]: The paths, none when the file is missing or does not parse.
        """
        path = root / self.ENFORCEMENT
        if not path.is_file():
            self.logger.debug("No %s in the tree: no enforcer is watched.", self.ENFORCEMENT)
            return set()
        try:
            paths = self._paths_in(json.loads(path.read_text(encoding="utf-8")))
        except ValueError as error:
            self.logger.warning("%s does not parse (%s): no enforcer is watched.", self.ENFORCEMENT, error)
            return set()
        self.logger.debug("%s names %d enforcers.", self.ENFORCEMENT, len(paths))
        return paths

    def _passing_on(self, name: str) -> bool:
        """Tell whether an importer passes an import on to its own importers: a package's or a test helper.

        Args:
            name (str): The importing file.

        Returns:
            bool: True for an ``__init__.py`` and for a Python file of the tests that is no test module.
        """
        if PurePosixPath(name).name == "__init__.py":
            return True
        return name.startswith(f"{self.ENGINE_TESTS}/") and not self.TEST_FILE.search(name)

    def _reached(self, name: str, graph: ImportGraph, through_all: bool = False) -> Set[str]:
        """Return the files that import a file, through the files that pass the import on.

        Args:
            name (str): The file, present or deleted.
            graph (ImportGraph): The imports of the tree.
            through_all (bool): Whether every importer passes it on, as in the harness, whose tests are few.

        Returns:
            Set[str]: The importing files.
        """
        found: Set[str] = set()
        todo = [name]
        while todo:
            for importer in graph.importers_of(todo.pop()):
                if importer in found or importer == name:
                    continue
                found.add(importer)
                if through_all or self._passing_on(importer):
                    todo.append(importer)
        self.logger.debug("%s reaches %d importing files.", name, len(found))
        return found

    def _mirror(self, name: str, root: Path) -> Optional[str]:
        """Return the test folder that mirrors the folder of an engine file, or its nearest parent that exists.

        Args:
            name (str): The file, under ``ENGINE_SOURCE``.
            root (Path): The tree.

        Returns:
            Optional[str]: ``tests/<path>`` for ``src/hscaffold/<path>/<file>``, None when no such folder exists.
        """
        parts = name[len(self.ENGINE_SOURCE) :].split("/")[:-1]
        for depth in range(len(parts), 0, -1):
            folder = "/".join([self.ENGINE_TESTS, *parts[:depth]])
            if (root / folder).is_dir():
                return folder
        self.logger.debug("No test folder mirrors %s.", name)
        return None

    def _test_target(self, name: str, root: Path) -> Optional[str]:
        """Return what pytest runs for a file of the tests: the test module, or the nearest folder holding tests.

        Args:
            name (str): The file, under ``ENGINE_TESTS``.
            root (Path): The tree.

        Returns:
            Optional[str]: The test module when it exists, else the nearest folder of it holding a test module.
        """
        if self.TEST_FILE.search(name):
            return name if (root / name).is_file() else None
        folder = PurePosixPath(name).parent
        while str(folder) != self.ENGINE_TESTS and folder.parts:
            if (root / folder).is_dir() and any((root / folder).glob("test_*.py")):
                return str(folder)
            folder = folder.parent
        self.logger.debug("No test module holds %s.", name)
        return None

    def _engine_target(self, name: str, root: Path) -> Optional[str]:
        """Return the test path of CI's engine job that judges one engine file.

        Args:
            name (str): A file of ``src/``, ``packaging/`` or the engine's tests.
            root (Path): The tree.

        Returns:
            Optional[str]: The test path, or None when none judges it.
        """
        if name.startswith(self.ENGINE_SOURCE):
            return self._mirror(name, root)
        if name.startswith(self.PACKAGING):
            return self.PACKAGING_TESTS if (root / self.PACKAGING_TESTS).is_dir() else None
        if name.startswith(f"{self.ENGINE_TESTS}/") and not self._harness(name):
            return self._test_target(name, root)
        return None

    def _engine_tests(self, files: List[str], graph: ImportGraph, root: Path) -> Set[str]:
        """Return the test paths of CI's engine job the changed files reach, with ``ALWAYS``.

        Args:
            files (List[str]): The changed files.
            graph (ImportGraph): The imports of the tree.
            root (Path): The tree.

        Returns:
            Set[str]: The test paths.
        """
        targets = {folder for folder in self.ALWAYS if (root / folder).is_dir()}
        for name in files:
            if self._harness(name):
                continue
            importers = [found for found in sorted(self._reached(name, graph)) if not found.endswith("/__init__.py")]
            for reached in [name, *importers]:
                target = None if self._harness(reached) else self._engine_target(reached, root)
                if target:
                    targets.add(target)
        self.logger.debug("Selected %d test paths of the engine job.", len(targets))
        return targets

    def _harness_test_files(self, root: Path) -> Dict[str, str]:
        """Return the Python files of the harness's tests, with their text.

        Args:
            root (Path): The tree.

        Returns:
            Dict[str, str]: Each file, from the root of the tree, and its text.
        """
        found: Dict[str, str] = {}
        for folder in self.HARNESS_TESTS:
            if (root / folder).is_dir():
                for path in (root / folder).rglob("*.py"):
                    found[path.relative_to(root).as_posix()] = path.read_text(encoding="utf-8", errors="replace")
        self.logger.debug("Read %d files of the harness's tests.", len(found))
        return found

    def _harness_tests(self, files: List[str], graph: ImportGraph, root: Path) -> Tuple[Set[str], str]:
        """Return the test paths of CI's harness job the changed files reach.

        Args:
            files (List[str]): The changed files.
            graph (ImportGraph): The imports of the tree.
            root (Path): The tree.

        Returns:
            Tuple[Set[str], str]: The test paths, and the harness file no test reaches, if any, in which case the
            paths are the whole harness job.
        """
        tests = self._harness_test_files(root)
        targets: Set[str] = set()
        for name in self.watched(root, files):
            if any(name.startswith(f"{folder}/") for folder in self.HARNESS_TESTS):
                target = self._test_target(name, root) if name.endswith(".py") else str(PurePosixPath(name).parent)
                targets.update([target] if target else [])
                continue
            reached = self._reached(name, graph, through_all=True)
            scripts = {
                PurePosixPath(found).name for found in [name, *reached] if not found.startswith(self.HARNESS_PACKAGES)
            }
            found = {test for test in reached if test in tests}
            found.update(test for test, text in tests.items() if any(script in text for script in scripts))
            if not found:
                self.logger.info("No test of the harness reaches %s: its whole job runs.", name)
                return {folder for folder in self.HARNESS_TESTS if (root / folder).is_dir()}, name
            for test in found:
                target = self._test_target(test, root)
                targets.update([target] if target else [])
        self.logger.debug("Selected %d test paths of the harness job.", len(targets))
        return targets, ""

    def _package_of(self, name: str) -> str:
        """Return the package a file belongs to: its feature folder, or its concern in the harness.

        Args:
            name (str): The file.

        Returns:
            str: ``<layer>/<feature>`` for the engine and its tests alike, deeper where ``DEEPER`` says, the
            harness package's first folder, or the file's folder.
        """
        for package in self.HARNESS_PACKAGES:
            if name.startswith(package):
                return package + name[len(package) :].split("/")[0]
        if any(name.startswith(f"{folder}/") for folder in self.HARNESS_TESTS):
            return "/".join(name.split("/")[:3])
        for prefix in (self.ENGINE_SOURCE, f"{self.ENGINE_TESTS}/"):
            if name.startswith(prefix):
                parts = name[len(prefix) :].split("/")[:-1]
                folder = "/".join(parts) + "/"
                depth = next((depth for start, depth in self.DEEPER.items() if folder.startswith(f"{start}/")), 2)
                return "/".join(parts[:depth])
        return str(PurePosixPath(name).parent)

    def _wide(self, files: List[str], graph: ImportGraph) -> List[str]:
        """Return the changed Python files imported by more than one package.

        Args:
            files (List[str]): The changed files.
            graph (ImportGraph): The imports of the tree.

        Returns:
            List[str]: The files, sorted.
        """
        wide = [
            name
            for name in files
            if name.endswith(".py") and len({self._package_of(found) for found in self._reached(name, graph)}) > 1
        ]
        self.logger.debug("%d changed modules are imported by more than one package.", len(wide))
        return sorted(wide)

    def _mypy_files(self, files: List[str], graph: ImportGraph, root: Path) -> List[str]:
        """Return the engine files mypy checks: the changed ones and those that import them.

        Args:
            files (List[str]): The changed files.
            graph (ImportGraph): The imports of the tree.
            root (Path): The tree.

        Returns:
            List[str]: The Python files of ``src/``, ``packaging/`` and the engine's tests that exist, sorted.
        """
        found: Set[str] = set()
        for name in [name for name in files if name.endswith(".py") and not self._harness(name)]:
            found.update([name, *self._reached(name, graph)])
        engine = (self.ENGINE_SOURCE, self.PACKAGING, f"{self.ENGINE_TESTS}/")
        kept = sorted(n for n in found if n.startswith(engine) and not self._harness(n) and (root / n).is_file())
        self.logger.debug("mypy checks %d files of the selection.", len(kept))
        return kept

    def _collapsed(self, paths: Set[str]) -> Tuple[str, ...]:
        """Return the paths without those inside another one.

        Args:
            paths (Set[str]): Test folders and files.

        Returns:
            Tuple[str, ...]: The paths, sorted, none inside another.
        """
        return tuple(sorted(path for path in paths if not any(path.startswith(f"{other}/") for other in paths)))

    ############################
    # Publicly Exposed Methods #
    ############################

    def watched(self, root: Path, files: List[str]) -> List[str]:
        """Return the files whose change turns CI's harness job on.

        Args:
            root (Path): The tree, whose ``ENFORCEMENT`` names more watched files.
            files (List[str]): The changed files.

        Returns:
            List[str]: The files under or equal to an entry of ``HARNESS_WATCHED``, or named by ``ENFORCEMENT``, in
            their order.
        """
        enforcers = self._enforcers(root)
        found = [
            name
            for name in files
            if name in enforcers
            or any(name.startswith(entry) if entry.endswith("/") else name == entry for entry in self.HARNESS_WATCHED)
        ]
        self.logger.debug("CI's harness job watches %d of %d changed files.", len(found), len(files))
        return found

    def full(self, reason: str) -> SuiteSelection:
        """Return the selection of a run of the whole suite.

        Args:
            reason (str): Why the whole suite runs.

        Returns:
            SuiteSelection: The full selection.
        """
        self.logger.info("The whole suite runs: %s.", reason)
        return SuiteSelection(SuiteMode.FULL, reason)

    def select(self, root: Path, files: Optional[List[str]], reason: str) -> SuiteSelection:
        """Return the tests and files a round judges, from the files changed since the last full run.

        Args:
            root (Path): The tree the checks run in.
            files (Optional[List[str]]): The files changed since the last full run and those that failed since it,
                None when they cannot be known.
            reason (str): Why they cannot be known, or what they were listed from.

        Returns:
            SuiteSelection: A selection, or the whole suite with its reason.
        """
        if files is None:
            return self.full(reason)
        fallback = self._fallback(files)
        if fallback:
            return self.full(fallback)
        graph = ImportGraph(root)
        unreadable = [name for name in graph.unreadable if name not in files]
        if unreadable:
            return self.full(f"{unreadable[0]} does not parse, so the files it imports are not known")
        harness, unreached = self._harness_tests(files, graph, root)
        note = f"; no test of the harness reaches {unreached}, so its whole job runs" if unreached else ""
        selection = SuiteSelection(
            mode=SuiteMode.SELECTED,
            reason=f"{reason}{note}",
            files=tuple(files),
            engine_tests=self._collapsed(self._engine_tests(files, graph, root)),
            harness_tests=self._collapsed(harness),
            mypy_files=tuple(self._mypy_files(files, graph, root)),
            wide=tuple(self._wide(files, graph)),
        )
        self.logger.info(
            "Selected %d test paths for %d changed files.", len(selection.engine_tests) + len(harness), len(files)
        )
        return selection
