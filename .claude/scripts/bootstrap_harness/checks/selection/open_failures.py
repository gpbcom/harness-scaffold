from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.checks.failures.failing_files import FailingFiles
from bootstrap_harness.checks.models.check_status import CheckStatus
from bootstrap_harness.models.json_types import JsonTypes


class OpenFailures:
    """The files a verdict's failed code checks name, which the next selected round must judge again (TKT-6).

    Attributes:
        PYTHON_CHECKS (Tuple[str, ...]): The checks a selection narrows, whose failures name the files to judge again.
        CODE_STOPPED (Tuple[str, ...]): The checks whose failure means no code check ran: nothing can be compared with.
        PROJECT_PREFIXES (Tuple[str, ...]): The folders of the Python code the checks judge.
        CHECKED_SUFFIXES (Tuple[str, ...]): The files ruff and mypy judge: Python files and Markdown pages.
        routing (FailingFiles): Reads the paths a tool prints and the test files pytest names as failing.
        logger (Logger): Logger instance.

    Notes:
        - A failed pytest check gives every test file of its ``FAILED`` and ``ERROR`` lines, uncut; ruff and mypy give
          every project file they print. Each check's output is read from its evidence file, below the command and
          the folder it ran in, which name the files it was given rather than those it failed on.
        - **A run that cannot be judged again by a selection gives None**: a check that timed out, a failure of the
          environment, a failed check that names no file, a missing evidence file, or a run whose code checks did not
          run (``onto develop``, ``heavy slot``). The next round then runs the whole suite.
        - The checks of the documents and of the folder limit run whole in every round: their failures name no file
          to add.
    """

    PYTHON_CHECKS: ClassVar[Tuple[str, ...]] = (
        "ruff format",
        "ruff check",
        "mypy",
        "pytest",
        "pytest harness",
        "pytest conventions",
    )
    CODE_STOPPED: ClassVar[Tuple[str, ...]] = ("onto develop", "heavy slot")
    PROJECT_PREFIXES: ClassVar[Tuple[str, ...]] = ("src/", "packaging/", "tests/", ".claude/", ".github/")
    CHECKED_SUFFIXES: ClassVar[Tuple[str, ...]] = (".py", ".md")

    def __init__(self, routing: Optional[FailingFiles] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            routing (Optional[FailingFiles]): Reads printed paths. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.routing = routing if routing else FailingFiles()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _named(self, name: str, out: str) -> Set[str]:
        """Return the files a failed check's output names.

        Args:
            name (str): The check.
            out (str): Its output.

        Returns:
            Set[str]: The failing test files for pytest, the project files printed for ruff and mypy.
        """
        if name.startswith("pytest"):
            found = {match.group("path") for match in map(self.routing.SUMMARY_LINE.match, out.splitlines()) if match}
        else:
            found = {
                path
                for path in self.routing.PRINTED_PATH.findall(out)
                if path.startswith(self.PROJECT_PREFIXES) and path.endswith(self.CHECKED_SUFFIXES)
            }
        self.logger.debug("The failed check %s names %d files.", name, len(found))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self, document: JsonTypes.Object, repository: Path) -> Optional[List[str]]:
        """Return the files the failed code checks of a verdict file name, or None when the run cannot be followed.

        Args:
            document (JsonTypes.Object): The verdict file, as ``VerdictFile.read`` gives it.
            repository (Path): The checkout whose ``docs/tickets/<ID>/tests-evidences/`` holds the outputs.

        Returns:
            Optional[List[str]]: The files, sorted, empty when every code check passed.
        """
        found: Set[str] = set()
        checks = document.get("checks")
        for check in checks if isinstance(checks, list) else []:
            if not isinstance(check, dict) or check.get("status") in (CheckStatus.PASSED, CheckStatus.SKIPPED):
                continue
            name = str(check.get("name"))
            failures = check.get("failures")
            listed = failures if isinstance(failures, list) else []
            if check.get("status") == CheckStatus.TIMED_OUT or name in self.CODE_STOPPED:
                self.logger.info("The check %s did not judge the code: no selection can follow it.", name)
                return None
            if any(isinstance(failure, dict) and failure.get("environment") for failure in listed):
                self.logger.info("The check %s failed on the environment: no selection can follow it.", name)
                return None
            if name not in self.PYTHON_CHECKS:
                continue
            evidence = repository / str(check.get("output") or "")
            text = evidence.read_text(encoding="utf-8", errors="replace") if evidence.is_file() else ""
            named = self._named(name, text.partition("\n\n")[2])
            if not named:
                self.logger.info("The failed check %s names no file: no selection can follow it.", name)
                return None
            found.update(named)
        self.logger.debug("The verdict leaves %d files to judge again.", len(found))
        return sorted(found)
