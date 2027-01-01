from __future__ import annotations

# Standard library imports
import shutil
import urllib.request
from http.client import HTTPException, HTTPResponse
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class PackageDownload(AsyncRunnable):
    """The one download of a file from a web address into a path.

    Attributes:
        url (str): The web address of the file.
        path (Path): The path the file is written to.
        timeout_s (float): The longest wait for each blocking network operation, in seconds.
        chunk_size_bytes (int): The size of the chunks the answer is copied in, in bytes.
        written_b (int): The bytes written, 0 until ``run()`` has finished.
        response (Optional[HTTPResponse]): The answer, ``None`` until ``initialize()`` opens it.
        logger (Logger): Logger instance.

    Notes:
        - It uses ``urllib``, not ``HttpExchange``, because the installer runs before the engine and httpx are
          installed.
        - Each blocking socket operation is bounded by ``timeout_s``.
        - One download is one run: build a new one through ``PackageDownloadFactory`` for each run.
        - **A download that fails can leave a partial file at ``path``.**
        - **The address is never written to a log line, since it may hold a token.**
    """

    def __init__(
        self, url: str, path: Path, timeout_s: float, chunk_size_bytes: int, logger: Optional[Logger] = None
    ) -> None:
        """Create the download, not started yet.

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
        self.written_b = 0
        self.response: Optional[HTTPResponse] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _copy(self, response: HTTPResponse) -> int:
        """Copy the answer to the path in chunks.

        Args:
            response (HTTPResponse): The open answer.

        Returns:
            int: The bytes written.

        Raises:
            OSError: When the answer cannot be read, ends before its announced length, or the file cannot be written.
        """
        self.logger.debug("Copying the answer to %s.", self.path)
        with self.path.open(mode="wb") as target:
            shutil.copyfileobj(response, target, self.chunk_size_bytes)
            written_b = target.tell()
        announced = response.headers.get("Content-Length")
        if announced is not None and announced.isdecimal() and written_b < int(announced):
            self.logger.error("The answer ended after %d bytes of %s.", written_b, announced)
            raise OSError(f"The download of {self.url} failed.")
        return written_b

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Open the answer of the web address.

        Raises:
            OSError: When the address cannot be reached, answers a status of 400 or more, or is too slow.
        """
        self.logger.debug("Opening the download for %s.", self.path)
        try:
            self.response = urllib.request.urlopen(self.url, timeout=self.timeout_s)
        except OSError as error:
            self.logger.error("Cannot open the download: %s.", type(error).__name__)
            raise
        except HTTPException as error:
            self.logger.error("Cannot open the download: %s.", type(error).__name__)
            raise OSError(f"The download of {self.url} failed.") from error

    async def run(self) -> None:
        """Write the answer to the path.

        Raises:
            OSError: When the answer is not open, cannot be read, is too slow, or the file cannot be written.
        """
        if self.response is None:
            self.logger.error("The download for %s is not initialised.", self.path)
            raise OSError(f"The download of {self.url} is not open.")
        try:
            self.written_b = self._copy(self.response)
        except OSError as error:
            self.logger.error("Cannot download to %s: %s.", self.path, type(error).__name__)
            raise
        except HTTPException as error:
            self.logger.error("Cannot download to %s: %s.", self.path, type(error).__name__)
            raise OSError(f"The download of {self.url} failed.") from error
        self.logger.info("Downloaded %d bytes to %s.", self.written_b, self.path)

    async def close(self) -> None:
        """Close the answer if it is open."""
        if self.response is None:
            return
        self.logger.debug("Closing the download for %s.", self.path)
        self.response.close()
