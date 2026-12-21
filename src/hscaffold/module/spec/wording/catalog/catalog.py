from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.exception import SEAppConfigSectionMissing, SEAppConfigUnreadable
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.model.module.spec.wording.catalog.catalog import WordingCatalog
from hscaffold.model.module.spec.wording.catalog.exception import SEInvalidWordingCatalogException
from hscaffold.module.spec.wording.exception import SEWordingCatalogUnreadable


class WordingCatalogSection:
    """Reads the settings of the wording checks from the engine's ``app.yaml``.

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that holds the settings.
        path (Optional[Path]): The ``app.yaml`` to read, the one shipped with the engine when ``None``.
        logger (Logger): The logger of the reader.
    """

    SECTION: ClassVar[str] = "spec-wording"

    def __init__(self, path: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the wording settings.

        Args:
            path (Optional[Path]): The ``app.yaml`` to read, the shipped one by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.path = path

    ############################
    # Publicly Exposed Methods #
    ############################

    def catalog(self) -> WordingCatalog:
        """Read the section and validate it as a wording catalogue.

        Returns:
            WordingCatalog: The settings of the wording checks.

        Raises:
            SEWordingCatalogUnreadable: If ``app.yaml`` is unreadable, has no such section or the section is refused.
        """
        self.logger.debug("Reading the section %s of app.yaml.", self.SECTION)
        try:
            data = AppConfigFile(self.path).section(self.SECTION)
            catalog = WordingCatalog.model_validate(data)
        except (SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidWordingCatalogException) as error:
            self.logger.error("The section %s cannot be read: %s", self.SECTION, type(error).__name__)
            raise SEWordingCatalogUnreadable(
                f"The section {self.SECTION} of app.yaml cannot be read: {error}",
                "Restore the section of app.yaml.",
            ) from error
        except ValidationError as error:
            self.logger.error("The section %s is refused: %s", self.SECTION, type(error).__name__)
            raise SEWordingCatalogUnreadable(
                f"The section {self.SECTION} of app.yaml is refused: {error}",
                "Fix the section of app.yaml.",
            ) from error
        self.logger.info("Read the section %s of app.yaml.", self.SECTION)
        return catalog
