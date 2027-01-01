from __future__ import annotations

# Standard library imports
import datetime
from logging import getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from tests.ci.release.probe.probe import UrlProbe
from tests.layout.documentation.benchmark.data.benchmark import Benchmark
from tests.layout.documentation.benchmark.schema.schema import BenchmarkFile


class ReleaseBenchmarkCheck:
    """Whether the published benchmark may go out with a release (REQ-T11-10 criterion 21).

    Attributes:
        AGE_MAX_DAYS (ClassVar[int]): The most days between the date of the page and the release.
        DATA (ClassVar[str]): The data file of the benchmark, relative to the repository.
        root (Path): The root of the repository.
        version (str): The version released.
        released (datetime.date): The day of the release.
        probe (UrlProbe): The probe that asks the sources.
        logger (Logger): The logger of the check.
    """

    AGE_MAX_DAYS: ClassVar[int] = 90
    DATA: ClassVar[str] = "docs/benchmark/benchmark.yaml"

    def __init__(self, root: Path, version: str, released: datetime.date, probe: UrlProbe) -> None:
        """Create the check of one release.

        Args:
            root (Path): The root of the repository.
            version (str): The version released.
            released (datetime.date): The day of the release.
            probe (UrlProbe): The probe that asks the sources.
        """
        self.root = root
        self.version = version
        self.released = released
        self.probe = probe
        self.logger = getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _date_problem(self, benchmark: Benchmark) -> Optional[str]:
        """Check the age of the page on the day of the release.

        Args:
            benchmark (Benchmark): The published benchmark.

        Returns:
            Optional[str]: The problem, ``None`` when the page is recent enough.
        """
        days = (self.released - benchmark.date).days
        self.logger.debug("The page is %d days old on the release.", days)
        if days <= self.AGE_MAX_DAYS:
            return None
        return (
            f"date: the page is dated {benchmark.date.isoformat()}, {days} days before the release on "
            f"{self.released.isoformat()}, more than {self.AGE_MAX_DAYS}."
        )

    def _version_problem(self, benchmark: Benchmark) -> Optional[str]:
        """Check the version of the engine the page scores.

        Args:
            benchmark (Benchmark): The published benchmark.

        Returns:
            Optional[str]: The problem, ``None`` when the page scores the version released.
        """
        self.logger.debug("The page scores version %s.", benchmark.engine_version)
        if benchmark.engine_version == self.version:
            return None
        return (
            f"version: the page scores version {benchmark.engine_version}, but the release is version {self.version}."
        )

    def _source_problems(self, benchmark: Benchmark) -> List[str]:
        """Check that every source of the page answers.

        Args:
            benchmark (Benchmark): The published benchmark.

        Returns:
            List[str]: One problem for each distinct silent source, in first-seen order.
        """
        silent = self.probe.silent([source.url for source in benchmark.every_source()])
        self.logger.debug("%d sources are silent.", len(silent))
        return [f"source: {url} did not answer after {self.probe.tries} tries." for url in silent]

    ############################
    # Publicly Exposed Methods #
    ############################

    def problems(self) -> List[str]:
        """List what stops the release.

        Returns:
            List[str]: The problems, the date, the version and then the sources, or the one problem of the schema.
                Empty when the page may be published.
        """
        try:
            benchmark = BenchmarkFile(self.root / self.DATA).read()
        except (ValueError, FileNotFoundError) as error:
            self.logger.warning("The benchmark cannot be read: %s.", type(error).__name__)
            return [f"schema: {error}"]
        stated = [self._date_problem(benchmark), self._version_problem(benchmark)]
        found = [problem for problem in stated if problem is not None] + self._source_problems(benchmark)
        if found:
            self.logger.warning("The benchmark has %d problems for release %s.", len(found), self.version)
        self.logger.info("Checked the benchmark for release %s.", self.version)
        return found
