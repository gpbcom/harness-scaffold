from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.packaging.download.download import PackageDownload
from hscaffold.core.runnable.factory.factory import RunnableFactory


class PackageDownloadFactory(RunnableFactory[PackageDownload]):
    """Factory that builds one download of a file.

    Attributes:
        url (str): The web address of the file.
        path (Path): The path the file is written to.
        timeout_s (float): The longest wait for each blocking network operation, in seconds.
        chunk_size_bytes (int): The size of the chunks the answer is copied in, in bytes.
        logger (Logger): Logger instance.
    """

    def __init__(
        self, url: str, path: Path, timeout_s: float, chunk_size_bytes: int, logger: Optional[Logger] = None
    ) -> None:
        """Create the factory.

        Args:
            url (str): The web address of the file.
            path (Path): The path the file is written to.
            timeout_s (float): The longest wait for each blocking network operation, in seconds.
            chunk_size_bytes (int): The size of the chunks the answer is copied in, in bytes.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.url = url
        self.path = path
        self.timeout_s = timeout_s
        self.chunk_size_bytes = chunk_size_bytes
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> PackageDownload:
        """Build a new download.

        Returns:
            PackageDownload: A new download, not yet run.
        """
        self.logger.debug("Creating a download for %s.", self.path)
        return PackageDownload(self.url, self.path, self.timeout_s, self.chunk_size_bytes)
