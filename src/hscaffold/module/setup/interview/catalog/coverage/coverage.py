from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.setup.interview.catalog.catalog import Catalog
from hscaffold.model.module.setup.interview.coverage.coverage import Coverage
from hscaffold.module.setup.interview.catalog.file import InterviewFile


class CoverageFile(InterviewFile[Coverage]):
    """The technical coverage of SimpleERP shipped with the tool, and its check against a catalogue.

    Attributes:
        COVERAGE_FILE (str): The name of the coverage file in its folder.
        folder (Path): The folder that holds the coverage file.
        logger (Logger): The logger of the file.
    """

    COVERAGE_FILE: ClassVar[str] = "simpleerp.yaml"

    def __init__(self, folder: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the coverage file.

        Args:
            folder (Optional[Path]): The folder of the file, the folder of this module by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__(Coverage)
        self.folder = folder if folder else Path(__file__).resolve().parent
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def load(self) -> Coverage:
        """Read the coverage file of the folder.

        Returns:
            Coverage: The validated coverage.
        """
        return self.read(self.folder / self.COVERAGE_FILE)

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
