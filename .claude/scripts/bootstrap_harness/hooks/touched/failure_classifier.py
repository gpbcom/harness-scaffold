from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.checks.check_tools import CheckTools


class FailureClassifier:
    """The judgement of a failed check: whether it blocks the worker, or belongs to someone else (TKT-4, TKT-19).

    Attributes:
        TEST_MODULE_ROOTS (Tuple[str, ...]): The modules a test imports that are its own helpers, never code the
            implementation brings.
        MISSING_TOOL (re.Pattern[str]): The output of a command that is not installed.
        PYTEST_FAILED (re.Pattern[str]): A failed or erroring test file in pytest's summary.
        MYPY_ERROR (re.Pattern[str]): The file of an ``error:`` line of mypy, never of a ``note:`` line.
        COLLECT_SECTION (re.Pattern[str]): The header of a collection error in pytest's output.
        SECTION_END (re.Pattern[str]): The line that ends a section of pytest's output.
        NO_MODULE (re.Pattern[str]): A module that cannot be found.
        NO_NAME (re.Pattern[str]): A name that cannot be imported from a module.
        TS_ERROR (re.Pattern[str]): A TypeScript error, with its code.
        NODE_ERROR (re.Pattern[str]): A Node error line.
        TS_MISSING (re.Pattern[str]): A TypeScript module, or a member of one, that cannot be found.
        TS_MISSING_CODES (Tuple[str, ...]): The TypeScript codes of a missing module or member.
        PROJECT_MODULE_PREFIXES (Tuple[str, ...]): The starts of a module of the project itself.
        NOT_FOUND_CODE (int): The exit code of a command that is not installed.
        logger (Logger): Logger instance.

    Notes:
        - Tests come first (TKT-4): a change made only of tests loads them, and an import of code the
          implementation brings later is expected, never a failure.
        - **A missing tool or third-party module is a note, never a failure**, as in the verifier (TKT-6).
    """

    TEST_MODULE_ROOTS: ClassVar[Tuple[str, ...]] = ("tests", "conftest", "backend")
    MISSING_TOOL: ClassVar[re.Pattern[str]] = re.compile(
        r"command not found|Command \"[^\"]+\" not found|: not found\s*$", re.MULTILINE
    )
    PYTEST_FAILED: ClassVar[re.Pattern[str]] = re.compile(r"^(?:FAILED|ERROR) ([^\s:]+\.py)\b", re.MULTILINE)
    MYPY_ERROR: ClassVar[re.Pattern[str]] = re.compile(r"^(\S+\.py):\d+: error:", re.MULTILINE)
    COLLECT_SECTION: ClassVar[re.Pattern[str]] = re.compile(r"^_+ ERROR collecting (\S+) _+$", re.MULTILINE)
    SECTION_END: ClassVar[re.Pattern[str]] = re.compile(r"^=+ ", re.MULTILINE)
    NO_MODULE: ClassVar[re.Pattern[str]] = re.compile(r"ModuleNotFoundError: No module named '([^']+)'")
    NO_NAME: ClassVar[re.Pattern[str]] = re.compile(r"ImportError: cannot import name '[^']+' from '([^']+)'")
    TS_ERROR: ClassVar[re.Pattern[str]] = re.compile(r"error TS(\d+): (.*)")
    NODE_ERROR: ClassVar[re.Pattern[str]] = re.compile(r"^\s*Error: (.*)$", re.MULTILINE)
    TS_MISSING: ClassVar[re.Pattern[str]] = re.compile(
        r"Cannot find module '([^']+)'|Module '\"([^\"]+)\"' has no exported member"
    )
    TS_MISSING_CODES: ClassVar[Tuple[str, ...]] = ("2305", "2307")
    PROJECT_MODULE_PREFIXES: ClassVar[Tuple[str, ...]] = (".", "/", "@/", "@simpleerp/")
    NOT_FOUND_CODE: ClassVar[int] = 127

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the classifier.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _expected_import(self, line: str, root: Path, checks: Optional[CheckTools]) -> Optional[str]:
        """Return the module a collection error imports when it is code not written yet.

        Args:
            line (str): The last error line of the collection error.
            root (Path): The tree checked.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            Optional[str]: The module, or ``None`` for a real error.
        """
        found = self.NO_MODULE.search(line) or self.NO_NAME.search(line)
        if not found:
            self.logger.debug("The collection error imports no missing module.")
            return None
        module = found.group(1)
        top = module.split(".")[0]
        if top in self.TEST_MODULE_ROOTS:
            self.logger.debug("The missing module %s is a test module: the error is real.", top)
            return None
        if top.startswith("erp_") or (checks is not None and checks.failures.first_party(top, root)):
            self.logger.debug("The missing module %s is code not written yet.", module)
            return module
        self.logger.debug("The missing module %s is not the repository's: the error is real.", top)
        return None

    def _classify_collection(self, out: str, root: Path, checks: Optional[CheckTools]) -> Tuple[bool, str]:
        """Judge a failed ``pytest --collect-only``: blocking unless every error imports code the implementation brings.

        Args:
            out (str): The output of the command.
            root (Path): The tree checked.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            Tuple[bool, str]: Whether it blocks, and the note when it does not.
        """
        headers = list(self.COLLECT_SECTION.finditer(out))
        if not headers:
            self.logger.debug("The collection output has no error section: it blocks.")
            return True, ""
        expected: List[str] = []
        for index, header in enumerate(headers):
            start = header.end()
            end = headers[index + 1].start() if index + 1 < len(headers) else len(out)
            ending = self.SECTION_END.search(out, start, end)
            body = out[start : ending.start() if ending else end]
            errors = [line for line in body.splitlines() if line.startswith("E ")]
            module = self._expected_import(errors[-1], root, checks) if errors else None
            if module is None:
                self.logger.debug("A collection error is real: it blocks.")
                return True, ""
            expected.append(f"{header.group(1)} imports {module}")
        self.logger.debug("Every one of %d collection errors imports code not written yet.", len(expected))
        return False, f"tests that import code not written yet, as expected: {'; '.join(expected)}."

    def _classify_typescript(self, out: str, tests_only: bool) -> Tuple[bool, str]:
        """Judge a failed type check or Playwright listing of tests written first: a missing project module is expected.

        Args:
            out (str): The output of the command.
            tests_only (bool): Whether the change is made only of tests.

        Returns:
            Tuple[bool, str]: Whether it blocks, and the note when it does not.
        """
        if not tests_only:
            self.logger.debug("The change is not made only of tests: the type check blocks.")
            return True, ""
        errors = [*self.TS_ERROR.findall(out), *[("", text) for text in self.NODE_ERROR.findall(out)]]
        if not errors:
            self.logger.debug("The output holds no type error: it blocks.")
            return True, ""
        modules: List[str] = []
        for code, text in errors:
            found = self.TS_MISSING.search(text)
            module = (found.group(1) or found.group(2)) if found else ""
            if (code and code not in self.TS_MISSING_CODES) or not module.startswith(self.PROJECT_MODULE_PREFIXES):
                self.logger.debug("A type error is real: it blocks.")
                return True, ""
            modules.append(module)
        self.logger.debug("Every one of %d type errors is a project module not written yet.", len(errors))
        return False, f"tests that import code not written yet, as expected: {', '.join(sorted(set(modules)))}."

    def _classify_pytest(self, out: str, others: Set[str]) -> Tuple[bool, str]:
        """Judge a failed test run: failures only in the ticket's other tasks' tests are theirs, not this worker's.

        Args:
            out (str): The output of the command.
            others (Set[str]): The test files of the ticket's other tasks.

        Returns:
            Tuple[bool, str]: Whether it blocks, and the note when it does not.
        """
        failing = set(self.PYTEST_FAILED.findall(out))
        self.logger.debug("%d test files fail, %d belong to other tasks.", len(failing), len(failing & others))
        if failing and failing <= others:
            return False, f"only tests of the ticket's other tasks fail ({', '.join(sorted(failing))}): left to them."
        return True, ""

    def _classify_mypy(self, out: str, others: Set[str]) -> Tuple[bool, str]:
        """Judge a failed mypy: errors only in the ticket's other tasks' tests are theirs, not this worker's.

        Args:
            out (str): The output of the command.
            others (Set[str]): The test files of the ticket's other tasks.

        Returns:
            Tuple[bool, str]: Whether it blocks, and the note when it does not.

        Notes:
            - Tests come first (TKT-4): a test of another task may not type-check until its implementation lands, and
              this worker may not touch it (TKT-19).
            - **Any error in a file that is not another task's still blocks**, and so does an output with no
              ``error:`` line.
        """
        failing = set(self.MYPY_ERROR.findall(out))
        self.logger.debug("%d files fail mypy, %d belong to other tasks.", len(failing), len(failing & others))
        if failing and failing <= others:
            return (
                False,
                f"only files of the ticket's other tasks fail mypy ({', '.join(sorted(failing))}): left to them.",
            )
        return True, ""

    ############################
    # Publicly Exposed Methods #
    ############################

    def classify(
        self, kind: str, out: str, root: Path, tests_only: bool, others: Set[str], checks: Optional[CheckTools]
    ) -> Tuple[bool, str]:
        """Return whether a failed command blocks the worker, and the note to print when it does not.

        Args:
            kind (str): The classifier of the command: ``pytest-collect``, ``typescript``, ``pytest``, ``mypy`` or
                empty.
            out (str): The output of the command.
            root (Path): The tree checked.
            tests_only (bool): Whether the change is made only of tests.
            others (Set[str]): The test files of the ticket's other tasks.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            Tuple[bool, str]: Whether it blocks, and the note when it does not.
        """
        self.logger.debug("Classifying a failed command of the kind %s.", kind or "(none)")
        if kind == "pytest-collect":
            return self._classify_collection(out, root, checks)
        if kind == "typescript":
            return self._classify_typescript(out, tests_only)
        if kind == "pytest":
            return self._classify_pytest(out, others)
        if kind == "mypy":
            return self._classify_mypy(out, others)
        return True, ""

    def missing_tool(self, code: int, out: str, root: Path, checks: Optional[CheckTools]) -> bool:
        """Tell whether a failure comes from a missing tool or third-party module, which is never the worker's failure.

        Args:
            code (int): The exit code of the command.
            out (str): Its output.
            root (Path): The tree checked.
            checks (Optional[CheckTools]): The parts of the verifier's checks, when given.

        Returns:
            bool: ``True`` when the environment, not the worker, is at fault.
        """
        if code == self.NOT_FOUND_CODE or self.MISSING_TOOL.search(out):
            self.logger.debug("The command failed on a missing tool, with exit code %d.", code)
            return True
        missing = checks is not None and bool(checks.failures.environment_failure(code, out, root))
        self.logger.debug("The environment is at fault: %s.", missing)
        return missing
