from __future__ import annotations

# Standard library imports
import xml.etree.ElementTree as ElementTree
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# First-party imports
from hscaffold.model.module.board.release.enums import ReleaseOutcome
from hscaffold.model.module.board.release.suite.suite import SuiteResult
from hscaffold.module.board.release.exception import SEReleaseReportMissing


class ReleaseReports:
    """Read the JUnit reports of the suites of a release and give their verdict (UC-F6-06, BR-F6-03).

    Attributes:
        REPORT_SUFFIX (ClassVar[str]): The suffix of a report file.
        SUITES_TAG (ClassVar[str]): The tag of a root that holds several suites.
        SUITE_TAG (ClassVar[str]): The tag of one suite.
        ACTION (ClassVar[str]): The action a missing report suggests.
        logger (Logger): The logger of the reader.

    Notes:
        - XML is parsed with the standard library, which never follows an external entity.
        - **Only suite names and counts are logged**, never the content of a report.
    """

    REPORT_SUFFIX: ClassVar[str] = ".xml"
    SUITES_TAG: ClassVar[str] = "testsuites"
    SUITE_TAG: ClassVar[str] = "testsuite"
    ACTION: ClassVar[str] = "Run the suites again, then release again."

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _result(self, suite: str, path: Path) -> SuiteResult:
        """Read the report of one suite.

        Args:
            suite (str): The name of the suite.
            path (Path): The report file.

        Returns:
            SuiteResult: The counts of the suite.

        Raises:
            SEReleaseReportMissing: If the file is missing, is not XML or holds a bad count.
        """
        if not path.is_file():
            self.logger.error("The report of the suite %s is missing.", suite)
            raise SEReleaseReportMissing(f"The report of the suite {suite} is missing.", self.ACTION)
        try:
            root = ElementTree.parse(path).getroot()
        except (ElementTree.ParseError, OSError) as error:
            self.logger.error("The report of the suite %s cannot be read: %s.", suite, type(error).__name__)
            raise SEReleaseReportMissing(
                f"The report of the suite {suite} cannot be read ({type(error).__name__}).", self.ACTION
            ) from error
        suites = list(root) if root.tag == self.SUITES_TAG else [root]
        tests = failures = skipped = 0
        time_s = 0.0
        try:
            for element in suites:
                if element.tag != self.SUITE_TAG:
                    continue
                tests += int(element.get("tests", "0"))
                failures += int(element.get("failures", "0")) + int(element.get("errors", "0"))
                skipped += int(element.get("skipped", "0"))
                time_s += float(element.get("time", "0"))
        except ValueError as error:
            self.logger.error("The report of the suite %s holds a count that is not a number.", suite)
            raise SEReleaseReportMissing(
                f"The report of the suite {suite} holds a count that is not a number.", self.ACTION
            ) from error
        passed = max(tests - failures - skipped, 0)
        self.logger.debug("Read %d passed and %d failed in the suite %s.", passed, failures, suite)
        return SuiteResult(name=suite, passed=passed, failed=failures, skipped=skipped, time_s=time_s)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, folder: Path, suites: Sequence[str]) -> List[SuiteResult]:
        """Read the report of each suite.

        Args:
            folder (Path): The folder of the reports.
            suites (Sequence[str]): The names of the suites, in order.

        Returns:
            List[SuiteResult]: One result per suite, in the order of ``suites``.

        Raises:
            SEReleaseReportMissing: If a report is missing or cannot be parsed.
        """
        results = [self._result(suite, folder / f"{suite}{self.REPORT_SUFFIX}") for suite in suites]
        self.logger.info("Read %d suite reports.", len(results))
        return results

    def verdict(self, results: Sequence[SuiteResult]) -> ReleaseOutcome:
        """Give the verdict of the suites.

        Args:
            results (Sequence[SuiteResult]): The results of the suites.

        Returns:
            ReleaseOutcome: ``PASSED`` when no suite failed, else ``FAILED``.
        """
        outcome = ReleaseOutcome.PASSED if all(result.failed == 0 for result in results) else ReleaseOutcome.FAILED
        self.logger.info("The verdict of %d suites is %s.", len(results), outcome.value)
        return outcome
