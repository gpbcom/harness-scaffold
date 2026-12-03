from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path, PurePosixPath
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools
from bootstrap_harness.hooks.touched.worker_changes import WorkerChanges


class CheckSelectors:
    """The selectors of the catalogue's rules: the test folders a worker's change calls checks for (TKT-13).

    Attributes:
        HARNESS_PREFIXES (Tuple[str, ...]): The folders of the harness's Python, judged by ``tests/conventions``.
        ENGINE_SOURCE (str): The source folder of the engine, whose tests mirror it under ``tests/``.
        REPOSITORY_TESTS (str): The repository's test folder, never run whole by the hook.
        CONVENTIONS (str): The tests of the rules of ``AGENT.md``, run when engine or harness code changed.
        TEST_MODULE (re.Pattern[str]): A test module, run by itself; any other test file loads its folder.
        notes (List[str]): The notes for the person, in the order they arise: the hook prints them on stderr.
        logger (Logger): Logger instance.

    Notes:
        - ``python-tests``: the tests of the change's own parts, never the whole ``tests/``: the folder of
          ``tests/`` that mirrors each changed ``src/<package>/<folder>/``, the folder of each changed repository
          test, and ``tests/conventions`` when engine or harness code changed. The verifier's ``checks.py`` runs CI's
          full selection, once, as the gate (TKT-6).
        - ``test-roots``: the test files the task wrote, grouped by the folder pytest runs them from.
    """

    HARNESS_PREFIXES: ClassVar[Tuple[str, ...]] = (".claude/", ".github/scripts/")
    ENGINE_SOURCE: ClassVar[str] = "src"
    REPOSITORY_TESTS: ClassVar[str] = "tests"
    CONVENTIONS: ClassVar[str] = "tests/conventions"
    TEST_MODULE: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)test_[^/]*\.py$|_test\.py$")

    def __init__(self, notes: List[str], logger: Optional[Logger] = None) -> None:
        """Create the selectors.

        Args:
            notes (List[str]): The notes for the person, shared with the other parts of the hook.
            logger (Optional[Logger]): Logger instance.
        """
        self.notes = notes
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _python_tests(self, root: Path, files: List[str], checks: Optional[CheckTools]) -> List[str]:
        """Return the test folders of the change's own parts, each run on its own, never the whole ``tests/``.

        Args:
            root (Path): The worktree.
            files (List[str]): The worker's files.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            List[str]: The test folders, sorted, none inside another.
        """
        folders: Set[str] = set()
        conventions = False
        for name in files:
            if not name.endswith(".py"):
                continue
            if name.startswith(f"{self.ENGINE_SOURCE}/"):
                conventions = True
                mirrored = checks.packages.test_folder_of(name, root) if checks is not None else None
                if mirrored:
                    folders.add(mirrored)
            elif name.startswith(self.HARNESS_PREFIXES):
                conventions = True
            elif name.startswith(f"{self.REPOSITORY_TESTS}/"):
                folder = str(PurePosixPath(name).parent)
                if folder != self.REPOSITORY_TESTS and (root / folder).is_dir():
                    folders.add(folder)
        if conventions and (root / self.CONVENTIONS).is_dir():
            folders.add(self.CONVENTIONS)
        found = sorted(folder for folder in folders if not any(folder.startswith(f"{other}/") for other in folders))
        self.logger.debug("Selected %d Python test folders for %d files.", len(found), len(files))
        return found

    def _test_roots(self, files: List[str]) -> Dict[Tuple[str, ...], List[str]]:
        """Group the Python test files the task wrote by the folder pytest runs them from.

        Args:
            files (List[str]): The worker's files.

        Returns:
            Dict[Tuple[str, ...], List[str]]: For each folder, its test modules; a helper loads its folder.
        """
        groups: Dict[Tuple[str, ...], List[str]] = {}
        for name in files:
            if not name.endswith(".py") or not WorkerChanges.TESTS_PATTERN.search(name):
                continue
            member = name if self.TEST_MODULE.search(name) else str(Path(name).parent)
            members = groups.setdefault((self.REPOSITORY_TESTS,), [])
            if member not in members:
                members.append(member)
        self.logger.debug("Grouped the test files of the task in %d folders.", len(groups))
        return groups

    ############################
    # Publicly Exposed Methods #
    ############################

    def select(
        self, kind: str, root: Path, files: List[str], checks: Optional[CheckTools]
    ) -> Dict[Tuple[str, ...], List[str]]:
        """Return the groups a selector picks, each with the files it covers.

        Args:
            kind (str): The selector: ``python-tests`` or ``test-roots``.
            root (Path): The tree checked.
            files (List[str]): The worker's files.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            Dict[Tuple[str, ...], List[str]]: For each group, its captured values and its files; nothing for an
            unknown selector.
        """
        self.logger.debug("Selecting with the selector %s.", kind)
        if kind == "python-tests":
            return {(folder,): [] for folder in self._python_tests(root, files, checks)}
        if kind == "test-roots":
            return self._test_roots(files)
        return {}
