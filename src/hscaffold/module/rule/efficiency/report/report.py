from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.file.text.exception import SETextFileUnreadable
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.rule.efficiency.enums import EfficiencySection
from hscaffold.module.rule.efficiency.exception import SEEfficiencyReportMissingError


class EfficiencyReportFile:
    """The efficiency report of a phase, as a file of the project.

    Attributes:
        DIR_DEFAULT (ClassVar[str]): The default folder of the reports, below the project root.
        FILE_NAME (ClassVar[str]): The name of a report, with its ``{phase}``.
        HEADINGS (ClassVar[Dict[EfficiencySection, str]]): The heading text of each section, in report order.
        root (Path): The project root.
        folder (str): The folder of the reports, below the root, written with ``/``.
        text_file (TextFile): The reader and writer of the files.
        logger (Logger): The logger of the class.

    Notes:
        - **No report text is logged**, only paths.
    """

    DIR_DEFAULT: ClassVar[str] = ".harness/efficiency"
    FILE_NAME: ClassVar[str] = "EFFICIENCY-{phase}.md"
    HEADINGS: ClassVar[Dict[EfficiencySection, str]] = {
        EfficiencySection.AT_A_GLANCE: "At a glance",
        EfficiencySection.TIME: "Time",
        EfficiencySection.TOKENS: "Tokens",
        EfficiencySection.REWORK: "Rework",
        EfficiencySection.GAPS: "Gaps",
        EfficiencySection.PERSON_LOAD: "Person load",
        EfficiencySection.LEVERS: "Levers",
        EfficiencySection.SOURCES: "Sources",
    }

    def __init__(
        self,
        root: Path,
        folder: Optional[str] = None,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the report file.

        Args:
            root (Path): The project root.
            folder (Optional[str]): The folder of the reports below the root, ``DIR_DEFAULT`` when ``None``.
            text_file (Optional[TextFile]): The file reader and writer, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.folder = folder if folder is not None else self.DIR_DEFAULT
        self.text_file = text_file if text_file else TextFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, phase: str) -> Path:
        """Give the path of the report of a phase.

        Args:
            phase (str): The phase, such as ``P3``.

        Returns:
            Path: The root, the parts of the folder, then the file name.
        """
        return self.root.joinpath(*self.folder.split("/"), self.FILE_NAME.format(phase=phase))

    def exists(self, phase: str) -> bool:
        """Tell whether the report of a phase exists.

        Args:
            phase (str): The phase.

        Returns:
            bool: ``True`` when the file exists.
        """
        found = self.path(phase).is_file()
        self.logger.debug("The report of %s exists: %s.", phase, found)
        return found

    def read(self, phase: str) -> str:
        """Read the report of a phase.

        Args:
            phase (str): The phase.

        Returns:
            str: The text, its line ends normalised.

        Raises:
            SEEfficiencyReportMissingError: If the file is absent or cannot be read.
        """
        path = self.path(phase)
        try:
            text = self.text_file.read(path)
        except SETextFileUnreadable as error:
            self.logger.error("The report of %s cannot be read.", phase)
            raise SEEfficiencyReportMissingError(
                f"There is no efficiency report for {phase}.",
                f"Write it first, as {path}.",
            ) from error
        self.logger.info("Read the report of %s.", phase)
        return text

    def write(self, phase: str, text: str) -> Path:
        """Write the report of a phase as UTF-8 with LF line ends.

        Args:
            phase (str): The phase.
            text (str): The report.

        Returns:
            Path: The file written.
        """
        path = self.path(phase)
        self.text_file.write(path, text)
        self.logger.info("Wrote the report of %s.", phase)
        return path

    def remove(self, phase: str) -> None:
        """Remove the report of a phase, doing nothing when it is absent.

        Args:
            phase (str): The phase.
        """
        self.text_file.remove(self.path(phase))
        self.logger.info("Removed the report of %s.", phase)
