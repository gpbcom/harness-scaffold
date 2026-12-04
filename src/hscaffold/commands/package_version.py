from __future__ import annotations

# Standard library imports
from importlib.metadata import version
from logging import Logger, getLogger
from typing import ClassVar, Optional


class PackageVersion:
    """Read the installed version of harness-scaffold.

    Attributes:
        DISTRIBUTION (str): Name of the installed distribution to read.
        logger (Logger): Logger of the reader.
    """

    DISTRIBUTION: ClassVar[str] = "harness-scaffold"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    # ------------------------------------------------------------------
    # Publicly Exposed Methods
    # ------------------------------------------------------------------

    def read(self) -> str:
        """Read the installed version of the distribution.

        Returns:
            str: The version, for example ``0.1.0.dev0``.

        Raises:
            PackageNotFoundError: When the distribution is not installed.
        """
        installed = version(self.DISTRIBUTION)
        self.logger.debug("Read version %s of %s.", installed, self.DISTRIBUTION)
        return installed
