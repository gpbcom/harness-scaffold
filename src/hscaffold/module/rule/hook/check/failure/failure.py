from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.model.module.rule.hook.owner.owner import FailureOwners


class FailureClassifier:
    """The judgement of a failed hand-back check: the worker's, or another's to fix (UC-F7-04, criterion 8).

    Attributes:
        MYPY_ERROR (ClassVar[re.Pattern[str]]): The file of an ``error:`` line of mypy, never of a ``note:`` line.
        RUFF_ERROR (ClassVar[re.Pattern[str]]): The file of a ``<path>:<line>:<column>`` line of ruff, in its concise
            or its full output.
        PYTEST_FAILED (ClassVar[re.Pattern[str]]): A failed or erroring test file in pytest's summary.
        CONVENTION_TESTS (ClassVar[str]): The folder of the convention tests, whose failures name the files that break
            a rule.
        FAILURE_SECTION (ClassVar[re.Pattern[str]]): The header of a failed test's section in pytest's output.
        SECTION_END (ClassVar[re.Pattern[str]]): The line that ends a section of pytest's output.
        CONVENTION_LOCATION (ClassVar[re.Pattern[str]]): The line of a section that places its failure in a convention
            test.
        NAMED_PATH (ClassVar[re.Pattern[str]]): A file or folder of the repository quoted in an assertion line.
        ANOTHER_TASK (ClassVar[str]): The holder of a file of the ticket's other tasks.
        logger (Logger): The logger of the classifier.

    Notes:
        - A failed convention test is judged on the files its breaches name, not on its own path. When no breach names
          a file, its own path stays named, so that the failure blocks.
        - No output text and no path is ever logged.
    """

    MYPY_ERROR: ClassVar[re.Pattern[str]] = re.compile(r"^([^\s:]+\.py):\d+: error:", re.MULTILINE)
    RUFF_ERROR: ClassVar[re.Pattern[str]] = re.compile(r"^(?:\s*--> )?([^\s:]+\.py):\d+:\d+\b", re.MULTILINE)
    PYTEST_FAILED: ClassVar[re.Pattern[str]] = re.compile(r"^(?:FAILED|ERROR) ([^\s:]+\.py)\b", re.MULTILINE)
    CONVENTION_TESTS: ClassVar[str] = "tests/convention/"
    FAILURE_SECTION: ClassVar[re.Pattern[str]] = re.compile(r"^_{3,} .+ _{3,}$", re.MULTILINE)
    SECTION_END: ClassVar[re.Pattern[str]] = re.compile(r"^=+ ", re.MULTILINE)
    CONVENTION_LOCATION: ClassVar[re.Pattern[str]] = re.compile(r"^tests/convention/\S+\.py:\d+: ", re.MULTILINE)
    NAMED_PATH: ClassVar[re.Pattern[str]] = re.compile(r"[\"']((?:src|tests)/[^\s'\":]+)")
    ANOTHER_TASK: ClassVar[str] = "another task"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the classifier.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _convention_names(self, output: str) -> Set[str]:
        """Give the files and folders the failed convention tests name.

        Args:
            output (str): The output of a failed check.

        Returns:
            Set[str]: The paths, without a final slash.

        Notes:
            - Only the ``E`` lines of the sections whose failure sits in ``tests/convention/`` are read.
        """
        headers = list(self.FAILURE_SECTION.finditer(output))
        named: Set[str] = set()
        for index, header in enumerate(headers):
            end = headers[index + 1].start() if index + 1 < len(headers) else len(output)
            ending = self.SECTION_END.search(output, header.end(), end)
            body = output[header.end() : ending.start() if ending else end]
            if not self.CONVENTION_LOCATION.search(body):
                continue
            for line in body.splitlines():
                if line.startswith("E "):
                    named.update(path.rstrip("/") for path in self.NAMED_PATH.findall(line))
        self.logger.debug("The failed convention tests name %d files or folders.", len(named))
        return named

    ############################
    # Publicly Exposed Methods #
    ############################

    def named_paths(self, output: str) -> List[str]:
        """Give the paths a failed check's output names.

        Args:
            output (str): The output of a failed check.

        Returns:
            List[str]: The POSIX paths, sorted and unique.
        """
        failed = set(self.PYTEST_FAILED.findall(output))
        breaches = self._convention_names(output)
        if breaches:
            failed = {path for path in failed if not path.startswith(self.CONVENTION_TESTS)}
        lines = self.MYPY_ERROR.findall(output) + self.RUFF_ERROR.findall(output)
        named = {path.replace("\\", "/") for path in [*lines, *failed, *breaches]}
        self.logger.debug("A failed check names %d paths.", len(named))
        return sorted(named)

    def holder(self, path: str, owners: FailureOwners) -> Optional[str]:
        """Name who holds a path, when it is neither the worker's nor nobody's.

        Args:
            path (str): The file or folder, a POSIX path relative to the repository.
            owners (FailureOwners): Who holds the files.

        Returns:
            Optional[str]: ``another task``, the ticket that holds it, or ``None`` when the worker or nobody does.

        Notes:
            - A folder that holds a file of the worker is the worker's: a rule on a folder may break by that file.
        """
        if path in owners.own or any(own.startswith(f"{path}/") for own in owners.own):
            self.logger.debug("A named path is the worker's own.")
            return None
        if path in owners.other_files:
            self.logger.debug("A named path is another task's.")
            return self.ANOTHER_TASK
        for holding in owners.open_tickets:
            for entry in holding.files:
                held = entry.rstrip("/")
                if path == held or path.startswith(f"{held}/"):
                    self.logger.debug("A named path is held by the ticket %s.", holding.ticket)
                    return holding.ticket
        self.logger.debug("Nobody holds a named path.")
        return None

    def others_only(self, output: str, owners: FailureOwners) -> Optional[str]:
        """Say whether a failed check names only files that others hold.

        Args:
            output (str): The output of a failed check.
            owners (FailureOwners): Who holds the files.

        Returns:
            Optional[str]: The note of the paths and their holders, or ``None`` when the failure blocks.
        """
        holders = {path: self.holder(path, owners) for path in self.named_paths(output)}
        if not holders or not all(holders.values()):
            self.logger.debug("The failure blocks.")
            return None
        held = ", ".join(f"{path} ({holder})" for path, holder in holders.items())
        self.logger.info("A failed check of %d paths is left to the done check.", len(holders))
        return f"{held}: left to the done check."
