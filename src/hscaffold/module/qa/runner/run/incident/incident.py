from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.qa.runner.enums import IncidentReason


class IsolationIncident:
    """The file that tells a person why a run was aborted for a breach of isolation.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the incident file, in the run folder.
        logger (Logger): The logger of the incident.

    Notes:
        - **The file names the offending file, never its content or the canary token.**
    """

    FILE_NAME: ClassVar[str] = "ISOLATION_INCIDENT.md"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the incident writer.

        Args:
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, folder: Path, reason: IncidentReason, path: Optional[str]) -> Path:
        """Write the incident file of a run.

        Args:
            folder (Path): The run folder.
            reason (IncidentReason): Why the isolation was broken.
            path (Optional[str]): The relative path of the offending file, or ``None`` when no file is at fault.

        Returns:
            Path: The incident file.
        """
        named = f"`{path}`" if path else "no single file"
        text = (
            "# Isolation incident\n\n"
            "The run was aborted because its isolation was broken. Nothing was filed.\n\n"
            f"- Reason: `{reason.value}`\n"
            f"- File: {named}\n\n"
            "The content of the file is not copied here. Check the file in the run folder, then run the fleet again.\n"
        )
        target = folder / self.FILE_NAME
        TextFile().replace_text(target, text)
        self.logger.info("Wrote the isolation incident %s for %s.", target, reason.value)
        return target
