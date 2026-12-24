from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.core.exception import SEException
from hscaffold.core.skill.exception import SESkillCatalogInvalid
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog


class HarnessCommandCatalogFile:
    """The reader of the catalogue of the commands of the harness, a section of app.yaml.

    Attributes:
        SECTION (ClassVar[str]): The key of the section of app.yaml that holds the commands.
        app (AppConfigFile): The configuration file to read.
        logger (Logger): The logger of the reader.
    """

    SECTION: ClassVar[str] = "harness-commands"

    def __init__(self, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader of the catalogue.

        Args:
            app (Optional[AppConfigFile]): The configuration file, the one shipped with the engine by default.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.app = app if app else AppConfigFile()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> HarnessCommandCatalog:
        """Read and validate the catalogue of the commands.

        Returns:
            HarnessCommandCatalog: The commands, in catalogue order.

        Raises:
            SESkillCatalogInvalid: If the section is missing or unreadable, is not a list, or a command or the
                catalogue is invalid.
        """
        try:
            section = self.app.section(self.SECTION)
            if isinstance(section, list):
                catalog = HarnessCommandCatalog.model_validate({"commands": section})
                self.logger.debug("Read %d harness commands.", len(catalog.commands))
                return catalog
        except (SEException, ValidationError) as error:
            self.logger.error("Invalid %s section in %s: %s.", self.SECTION, self.app.path, type(error).__name__)
            raise SESkillCatalogInvalid(
                f"Invalid {self.SECTION} section in {self.app.path}.",
                "Make it a list of commands, each with its name, words, kind and summary.",
            ) from error
        self.logger.error("The %s section of %s is not a list.", self.SECTION, self.app.path)
        raise SESkillCatalogInvalid(
            f"The {self.SECTION} section of {self.app.path} is not a list.",
            "Make it a list of commands, each with its name, words, kind and summary.",
        )
