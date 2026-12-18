from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.coverage.coverage import Coverage
from hscaffold.module.setup.interview.catalog.file import InterviewFile
from hscaffold.module.setup.interview.exception import SEInterviewFileMissing, SEInterviewFileUnreadable


class CoverageFile(InterviewFile[Coverage]):
    """The technical coverage of SimpleERP shipped with the tool, and its check against a catalogue.

    Attributes:
        COVERAGE_FILE (ClassVar[str]): The name of the coverage file in a folder on disk.
        COVERAGE_SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the shipped coverage.
        folder (Optional[Path]): The folder that holds the coverage file, or ``None`` for ``app.yaml``.
        config (AppConfigFile): The configuration file of the engine.
        logger (Logger): The logger of the file.
    """

    COVERAGE_FILE: ClassVar[str] = "simpleerp.yaml"
    COVERAGE_SECTION: ClassVar[Tuple[str, str]] = ("interview-coverage", "simpleerp")

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the coverage file.

        Args:
            folder (Optional[Path]): The folder of the file, ``app.yaml`` by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(Coverage)
        self.folder = folder
        self.config = AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self) -> Coverage:
        """Read the coverage of the folder, or of ``app.yaml`` when there is no folder.

        Returns:
            Coverage: The validated coverage.

        Raises:
            SEInterviewFileMissing: If the section of ``app.yaml`` does not exist.
            SEInterviewFileUnreadable: If ``app.yaml`` cannot be read or is not YAML.
            SEInterviewFileInvalid: If the data does not validate.
        """
        if self.folder is not None:
            return self.read(self.folder / self.COVERAGE_FILE)
        try:
            data = self.config.section(*self.COVERAGE_SECTION)
        except SEAppConfigSectionMissing as error:
            self.logger.error("The section %s of %s is missing.", ".".join(self.COVERAGE_SECTION), self.config.path)
            raise SEInterviewFileMissing(
                f"The section {'.'.join(self.COVERAGE_SECTION)} of {self.config.path} is missing.",  # noqa: E501
                "Restore the section in app.yaml.",
            ) from error
        except SEAppConfigUnreadable as error:
            self.logger.error("Cannot read %s: %s.", self.config.path, type(error).__name__)
            raise SEInterviewFileUnreadable(
                f"Cannot read {self.config.path}.",
                "Check that app.yaml is a YAML file in UTF-8 that you may read.",
            ) from error
        coverage = self._validate(self.config.path, data)
        self.logger.info("Read the coverage of %s.", self.config.path)
        return coverage

    def uncovered(self, coverage: Coverage, reference: Catalog) -> List[str]:
        """Name every row that no topic of the catalogue covers.

        Args:
            coverage (Coverage): The coverage to check.
            reference (``Catalog``): The catalogue the rows must be covered by.

        Returns:
            List[str]: One line per problem, in row order, each starting with the topic of its row.
        """
        known = reference.ids
        lines: List[str] = []
        for row in coverage.rows:
            if not row.covered_by and not row.gap:
                lines.append(f"{row.topic} ({row.source}): covered-by is empty and no gap is set.")
            for topic_id in row.covered_by:
                if topic_id not in known:
                    lines.append(
                        f"{row.topic} ({row.source}): covered-by names {topic_id}, which the catalogue does not hold."
                    )
        for line in lines:
            self.logger.warning("%s", line)
        self.logger.info("Checked %d rows of the coverage, %d problems found.", len(coverage.rows), len(lines))
        return lines
