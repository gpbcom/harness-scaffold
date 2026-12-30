from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.packaging.listing.listing import RegistryListing
from hscaffold.core.runnable.factory.factory import RunnableFactory


class RegistryListingFactory(RunnableFactory[RegistryListing]):
    """Factory that builds one registry listing of a tool environment.

    Attributes:
        interpreter (Path): The Python interpreter of the tool environment.
        script (Path): The script the interpreter runs.
        logger (Logger): Logger instance.
    """

    def __init__(self, interpreter: Path, script: Path, logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            interpreter (Path): The Python interpreter of the tool environment.
            script (Path): The script the interpreter runs.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.interpreter = interpreter
        self.script = script
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> RegistryListing:
        """Build a new registry listing.

        Returns:
            RegistryListing: A new listing, not yet run.
        """
        self.logger.debug("Creating a registry listing for %s.", self.interpreter)
        return RegistryListing(self.interpreter, self.script)
