from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.layout.backend_layout import BackendLayout


class FailingFiles:
    """The routing of a failed check to the ticket's files its output names, so that the right task fixes it.

    Attributes:
        FAILING_FILES_MAX (int): The most files one failure goes to.
        HIT_LINES_MAX (int): The most output lines kept for one file.
        LIST_LINE_FILES (int): The most changed files a line may name and still be a failure, not a list.
        PRINTED_PATH (re.Pattern[str]): A path of at least two components, as a tool prints it.
        IMAGE_TESTS (str): The folder of a package's image tests.
        ERROR_LINE (re.Pattern[str]): A line of pytest's failure explanation, which starts with ``E``.
        EXCERPT_MAX (int): The most characters kept of a line for one of the several files it names.
        QUOTED (re.Pattern[str]): A string literal as pytest prints it, in single or double quotes.
        ESCAPED_NEWLINE (str): The escape of a line end inside a printed string literal.
        SUMMARY_LINE (re.Pattern[str]): A line of pytest's short summary, which names the file of a failed test.
        TEST_LOCATION (re.Pattern[str]): The line of a traceback that names a test file and its line.
        logger (Logger): Logger instance.

    Notes:
        - A tool reports the file it fails on (``backend/services/sales/tests/service/test_x.py:27:18``), which is
          rarely the first file it was given (L-32).
        - **A line of pytest's failure explanation is a failure, however many files it names** (L-45): a convention
          test asserts that its list of offenders is empty (``assert not [...]``), so its ``E`` line names every
          offending file. Read as a list, it sent the failure to none of them. Each file named by a line that names
          several keeps only its own part of the line, from its path to the next file's, so that its fixer reads its
          own offence first.
        - **A string that holds a line end is a file's text, and names no file** (L-68): a test that asserts a README
          holds a heading has its whole text quoted on one ``E`` line, and the files that text mentions were sent the
          failure (T0.11: ``mkdocs.yml``, ``pyproject.toml`` and ``uv.lock``, whose fixers were blocked on the
          README). The file the test reads is still named, on the source line pytest prints above.
        - **A failed test names its file, changed or not** (``failing_tests``): a test the ticket did not change failed
          on the ticket's code, its output named no changed file, and the failure went to the folder ``tests``, which
          no task owns, so no fix ran (T7.08).
    """

    FAILING_FILES_MAX: ClassVar[int] = 10
    HIT_LINES_MAX: ClassVar[int] = 12
    LIST_LINE_FILES: ClassVar[int] = 2
    PRINTED_PATH: ClassVar[re.Pattern[str]] = re.compile(r"[\w.\-]+(?:/[\w.\-]+)+")
    IMAGE_TESTS: ClassVar[str] = "/tests/image/"
    ERROR_LINE: ClassVar[re.Pattern[str]] = re.compile(r"^E\s")
    EXCERPT_MAX: ClassVar[int] = 400
    QUOTED: ClassVar[re.Pattern[str]] = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"")
    ESCAPED_NEWLINE: ClassVar[str] = "\\n"
    SUMMARY_LINE: ClassVar[re.Pattern[str]] = re.compile(r"^(?:FAILED|ERROR) (?P<path>[\w.\-/]+\.py)(?=::| - |$)")
    TEST_LOCATION: ClassVar[re.Pattern[str]] = re.compile(
        r"^(?P<path>(?:[\w.\-]+/)*(?:test_[\w.\-]+|conftest)\.py):\d+: \w+"
    )

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the routing.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _position(self, line: str, name: str) -> int:
        """Return where a line names a changed file.

        Args:
            line (str): A line of the output.
            name (str): A changed file the line names.

        Returns:
            int: The index of its path in the line, whole or printed from a package root, or -1.
        """
        if name in line:
            return line.index(name)
        printed = [path for path in self.PRINTED_PATH.findall(line) if name.endswith("/" + path)]
        self.logger.debug("%s is printed from a package root in %d places.", name, len(printed))
        return line.index(printed[0]) if printed else -1

    def _without_quoted_text(self, line: str) -> str:
        """Return a line of output without the string literals that hold a line end: the text of a file, quoted.

        Args:
            line (str): A line of the output.

        Returns:
            str: The line, each such literal replaced by ``'...'``.
        """
        if self.ESCAPED_NEWLINE not in line:
            return line
        kept = self.QUOTED.sub(
            lambda found: "'...'" if self.ESCAPED_NEWLINE in found.group(0) else found.group(0), line
        )
        self.logger.debug("Left out the quoted text of a line: %d of %d characters kept.", len(kept), len(line))
        return kept

    def _excerpt(self, line: str, name: str, changed: List[str]) -> str:
        """Return the part of a line about one changed file, when the line names several (L-45).

        Args:
            line (str): A line of the output that names ``name``.
            name (str): The changed file.
            changed (List[str]): The files the ticket changed.

        Returns:
            str: The line itself when it names no other changed file, else the text from the file's path to the next
            changed file's path, at most ``EXCERPT_MAX`` characters.
        """
        start = self._position(line, name)
        others = [self._position(line, other) for other in changed if other != name and self.names_file(line, other)]
        later = [index for index in others if index > start]
        if start < 0 or not others:
            self.logger.debug("The line names no other changed file than %s.", name)
            return line
        end = min(later) if later else len(line)
        self.logger.debug("The line names %d other changed files: %s is cut out.", len(others), name)
        return line[start:end].rstrip(" ,'\"[]")[: self.EXCERPT_MAX]

    ############################
    # Publicly Exposed Methods #
    ############################

    def names_file(self, line: str, name: str) -> bool:
        """Tell whether an output line names a changed file (L-34 d).

        Args:
            line (str): A line of the output.
            name (str): A changed file.

        Returns:
            bool: True when the line holds the whole path, or a path printed from a package root that the changed
            file's path ends with (``src/app.ts`` names ``frontend/backoffice/src/app.ts``).
        """
        if name in line:
            return True
        named = any(name.endswith("/" + printed) for printed in self.PRINTED_PATH.findall(line))
        self.logger.debug("The line names %s from a package root: %s.", name, named)
        return named

    def failing_files(self, out: str, changed: List[str]) -> List[Tuple[str, str]]:
        """Return the ticket's files a failed check's output names, each with the output lines that name it (L-32).

        Args:
            out (str): The output of the check.
            changed (List[str]): The files the ticket changed.

        Returns:
            List[Tuple[str, str]]: Each file named, in the order of ``changed``, with its lines.

        Notes:
            A line naming many of the ticket's files is a list (an echoed command, a list of files checked), not a
            failure, unless it is a line of pytest's failure explanation, which lists the offenders of a test (L-45).
            More than ``FAILING_FILES_MAX`` files are cut to that many, with a warning: the next round gets the rest.
        """
        lines = [
            line
            for line in map(self._without_quoted_text, out.splitlines())
            if self.ERROR_LINE.match(line)
            or sum(self.names_file(line, name) for name in changed) <= self.LIST_LINE_FILES
        ]
        found: List[Tuple[str, str]] = []
        for name in sorted(changed, key=len, reverse=True):
            hits = [self._excerpt(line, name, changed) for line in lines if self.names_file(line, name)]
            if hits and not any(name in other for other, _ in found):
                found.append((name, "\n".join(hits[: self.HIT_LINES_MAX])))
        order = {name: index for index, name in enumerate(changed)}
        if len(found) > self.FAILING_FILES_MAX:
            self.logger.warning(
                "The output names %d changed files: the failure goes to the first %d.",
                len(found),
                self.FAILING_FILES_MAX,
            )
        return sorted(found, key=lambda pair: order.get(pair[0], 0))[: self.FAILING_FILES_MAX]

    def failing_tests(self, out: str, root: Path) -> List[Tuple[str, str]]:
        """Return the test files pytest names as failing, each with the output lines that name it.

        Args:
            out (str): The output of pytest.
            root (Path): The tree pytest ran in.

        Returns:
            List[Tuple[str, str]]: Each file of the tree named, in the order of the output, with its lines.

        Notes:
            The files are those of the ``FAILED`` and ``ERROR`` lines of the short summary; an output without them
            gives those of its ``<test file>:<line>:`` locations. More than ``FAILING_FILES_MAX`` files are cut to that
            many, with a warning.
        """
        summary: Dict[str, List[str]] = {}
        locations: Dict[str, List[str]] = {}
        for line in out.splitlines():
            for pattern, found in ((self.SUMMARY_LINE, summary), (self.TEST_LOCATION, locations)):
                match = pattern.match(line)
                if match and (root / match.group("path")).is_file():
                    found.setdefault(match.group("path"), []).append(line[: self.EXCERPT_MAX])
        named = [
            (path, "\n".join([*locations.get(path, []), *summary.get(path, [])][: self.HIT_LINES_MAX]))
            for path in (summary or locations)
        ]
        if len(named) > self.FAILING_FILES_MAX:
            self.logger.warning(
                "pytest names %d failing files: the failure goes to the first %d.", len(named), self.FAILING_FILES_MAX
            )
        self.logger.debug("pytest names %d failing test files.", len(named))
        return named[: self.FAILING_FILES_MAX]

    def image_test_dockerfiles(self, out: str, files: List[str], root: Path) -> List[str]:
        """Return the Dockerfile of each package whose image tests (``<package>/tests/image/``) a failed check names.

        Args:
            out (str): The output of the check.
            files (List[str]): The files the failure goes to.
            root (Path): The tree the check ran in.

        Returns:
            List[str]: The Dockerfiles.

        Notes:
            An image test builds the package's image and starts it: when it fails, the cause is as often the
            ``Dockerfile`` as the test (T0.14: the service crashed in its container, and the fix rounds went to the
            test only). The failure goes to the owners of both. The paths are those of the failure and those the output
            prints, absolute ones included (a traceback in the clean tree).
        """
        printed = ["/" + path for path in [*files, *self.PRINTED_PATH.findall(out)] if self.IMAGE_TESTS in "/" + path]
        found = []
        for package in BackendLayout(root).package_folders():
            if (root / package / "Dockerfile").is_file() and any(
                f"/{package}{self.IMAGE_TESTS}" in path for path in printed
            ):
                found.append(f"{package}/Dockerfile")
        self.logger.debug("%d Dockerfiles share the failure of an image test.", len(found))
        return found
