from __future__ import annotations

# Standard library imports
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotUnwritable


class ScreenshotFile:
    """A screenshot PNG file, written whole or not at all.

    Attributes:
        STAGING_SUFFIX (ClassVar[str]): The end of the name of a staging file.
        logger (Logger): The logger of the class.
    """

    STAGING_SUFFIX: ClassVar[str] = ".staging.png"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the handler of screenshot files.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def staging(self, path: Path) -> Path:
        """Give the hidden staging file of a screenshot.

        Args:
            path (Path): The screenshot.

        Returns:
            Path: The staging file, beside the screenshot.
        """
        return path.parent / ("." + path.stem + self.STAGING_SUFFIX)

    def publish(self, staging: Path, path: Path) -> bool:
        """Move a staging file onto its screenshot, unless the screenshot already holds the same bytes.

        Args:
            staging (Path): The staging file.
            path (Path): The screenshot.

        Returns:
            bool: True when the screenshot was written, False when it already held these bytes.

        Raises:
            SESpecScreenshotUnwritable: When the screenshot cannot be written.

        Notes:
            - The staging file is removed in every case.
        """
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.is_file() and path.read_bytes() == staging.read_bytes():
                staging.unlink(missing_ok=True)
                self.logger.debug("The screenshot %s is unchanged.", path)
                return False
            os.replace(staging, path)
        except OSError as error:
            staging.unlink(missing_ok=True)
            self.logger.error("The screenshot %s cannot be written: %s", path, type(error).__name__)
            raise SESpecScreenshotUnwritable(
                f"{path} cannot be written.",
                "Check that the folder exists and is writable.",
            ) from error
        self.logger.info("Wrote the screenshot %s.", path)
        return True

    def discard(self, path: Path) -> None:
        """Remove a file when it exists.

        Args:
            path (Path): The file.
        """
        if path.exists():
            path.unlink()
            self.logger.info("Removed %s.", path)
