from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig


class ThrottleSettingsReader:
    """The throttle settings of a repository, read from its harness.yaml.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The name of the configuration file.
        logger (Logger): The logger of the reader.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, folder: Path) -> Optional[OrchestratorThrottleConfig]:
        """Read ``orchestrator.throttle`` of the nearest harness.yaml of a folder or of its parents.

        Args:
            folder (Path): The folder to start from.

        Returns:
            Optional[OrchestratorThrottleConfig]: The section, or ``None`` when there is no file or no section,
                or when the file is unusable.

        Notes:
            - **Nothing is raised**, since a broken file must not stop an agent: it is logged at ``WARNING``.
        """
        try:
            start = folder.resolve()
            for parent in (start, *start.parents):
                path = parent / type(self).CONFIG_FILE
                if path.exists():
                    orchestrator = HarnessConfigFile().load(path).orchestrator
                    self.logger.debug("Read the throttle settings of %s.", path)
                    return orchestrator.throttle if orchestrator else None
        except Exception as error:
            self.logger.warning("The harness.yaml of %s is unusable: %s.", folder, type(error).__name__)
            return None
        self.logger.debug("No harness.yaml was found from %s.", folder)
        return None
