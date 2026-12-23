from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.qa.report.exception import SEReportUnwritable


class RunReportFile:
    """The report file of a run, ``<run folder>/REPORT.md`` (S-F8-01, UC-F8-05).

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the report file.
        folder (Path): The run folder.
        logger (Logger): The logger of the file.

    Notes:
        - The bytes are written in binary so that the line ends stay LF on every system.
    """

    FILE_NAME: ClassVar[str] = "REPORT.md"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Create the file.

        Args:
            folder (Path): The run folder.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self) -> Path:
        """Give the path of the report file.

        Returns:
            Path: The run folder joined with ``REPORT.md``.
        """
        return self.folder / self.FILE_NAME

    def write(self, text: str) -> Path:
        """Write the report, leaving a file with the same bytes untouched.

        Args:
            text (str): The report, without a final newline.

        Returns:
            Path: The path of the file.

        Raises:
            SEReportUnwritable: If the file cannot be written.
        """
        path = self.path()
        data = (text + "\n").encode("utf-8")
        try:
            if path.is_file() and path.read_bytes() == data:
                self.logger.debug("The report %s is unchanged.", path)
                return path
            self.folder.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        except OSError as error:
            self.logger.error("The report %s cannot be written: %s.", path, type(error).__name__)
            raise SEReportUnwritable(
                f"Cannot write the report {path} ({type(error).__name__}).",
                "Check that the run folder can be written, then run the report again.",
            ) from error
        self.logger.info("Wrote the report %s.", path)
        return path
