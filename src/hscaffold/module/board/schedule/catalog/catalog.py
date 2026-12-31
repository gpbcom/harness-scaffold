from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.schedule.catalog.catalog import BoardScheduleCatalog
from hscaffold.module.board.schedule.exception import SEScheduleCatalogUnreadableError


class BoardScheduleCatalogSection:
    """Read the ``board-schedule`` section of ``app.yaml`` into the catalogue of the scheduled run.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the catalogue.
        config (AppConfigFile): The configuration file of the engine.
        logger (Logger): The logger of the reader.
    """

    SECTION: ClassVar[str] = "board-schedule"

    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            config (Optional[AppConfigFile]): The configuration file, or ``None`` for the shipped ``app.yaml``.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        self.config = config if config else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> BoardScheduleCatalog:
        """Read and validate the ``board-schedule`` section.

        Returns:
            BoardScheduleCatalog: The validated catalogue.

        Raises:
            SEScheduleCatalogUnreadableError: If the file or the section is missing or unreadable, or the section is
                refused by the model.
        """
        self.logger.debug("Reading the %s section of %s.", self.SECTION, self.config.path)
        try:
            catalog = BoardScheduleCatalog.model_validate(self.config.section(self.SECTION))
        except (
            SEAppConfigUnreadable,
            SEAppConfigSectionMissing,
            SEInvalidModelException,
            ValidationError,
        ) as error:
            self.logger.error("Cannot read the %s section: %s.", self.SECTION, type(error).__name__)
            raise SEScheduleCatalogUnreadableError(
                f"Cannot read the {self.SECTION} section of {self.config.path}.",
                "Check that the section exists and that each of its keys is valid.",
            ) from error
        self.logger.info("Read the %s section.", self.SECTION)
        return catalog
