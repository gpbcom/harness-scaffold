from __future__ import annotations

# Standard library imports
import asyncio
import logging
import os
import sys
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.http.exception import SEHttpError
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory


class PackageIndex:
    """Question put to the JSON API of a package index: is this version already published?

    Attributes:
        NAME (str): Name of the package asked about by default.
        PYPI_URL (str): Address of the real index.
        TEST_URL (str): Address of the test index.
        TIMEOUT_S (float): Default time, in seconds, to wait for the index.
        url (str): Address of the index, without its trailing slash.
        name (str): Name of the package asked about.
        timeout_s (float): Time, in seconds, to wait for the index.
        logger (Logger): Logger of the index.

    Notes:
        - The release workflows run this file by path with the project installed, since it imports ``hscaffold``,
          and it is never imported as a package.
        - A version that exists makes the workflow skip the publication, so that a second run for one tag publishes
          nothing twice.
    """

    NAME: ClassVar[str] = "harness-scaffold"
    PYPI_URL: ClassVar[str] = "https://pypi.org"
    TEST_URL: ClassVar[str] = "https://test.pypi.org"
    TIMEOUT_S: ClassVar[float] = 10.0

    def __init__(
        self,
        url: str,
        name: Optional[str] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the question.

        Args:
            url (str): Address of the index.
            name (Optional[str]): Package name, ``NAME`` when ``None``.
            timeout_s (Optional[float]): Time to wait in seconds, ``TIMEOUT_S`` when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.url = url.rstrip("/")
        self.name = name if name is not None else self.NAME
        self.timeout_s = timeout_s if timeout_s is not None else self.TIMEOUT_S
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def release_url(self, version: str) -> str:
        """Build the address of the JSON document of one release.

        Args:
            version (str): Version asked about.

        Returns:
            str: The address of the release.
        """
        return f"{self.url}/pypi/{self.name}/{version}/json"

    def report(self, version: str, exists: bool) -> str:
        """Write the sentence that says what happens to a version.

        Args:
            version (str): Version asked about.
            exists (bool): Whether the index already holds it.

        Returns:
            str: One sentence.
        """
        if exists:
            return f"Version {version} of {self.name} already exists on {self.url}: nothing is published."
        return f"Version {version} of {self.name} is not on {self.url} yet: it is published."

    @staticmethod
    def main() -> int:
        """Ask the index named by the environment and write the answer.

        Returns:
            int: 0 when the answer is written, 1 when the index cannot be read, 2 when no version is given.

        Notes:
            - The logs go to the standard error, so the standard output holds the answer alone.
        """
        logging.basicConfig(stream=sys.stderr, level=logging.WARNING)
        version = os.environ.get("HSCAFFOLD_RELEASE_VERSION", "")
        if not version:
            sys.stdout.write("HSCAFFOLD_RELEASE_VERSION is not set.\n")
            return 2
        index = PackageIndex(os.environ.get("HSCAFFOLD_PACKAGE_INDEX") or PackageIndex.PYPI_URL)
        try:
            exists = asyncio.run(index.has(version))
        except SEHttpError:
            sys.stdout.write(f"The index {index.url} could not be read.\n")
            return 1
        sentence = index.report(version, exists)
        sys.stdout.write(sentence + "\n")
        output_path = os.environ.get("GITHUB_OUTPUT")
        if output_path:
            with open(output_path, "a", encoding="utf-8") as output:
                output.write(f"exists={'true' if exists else 'false'}\n")
        summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary_path:
            with open(summary_path, "a", encoding="utf-8") as summary:
                summary.write(sentence + "\n")
        index.logger.info("Wrote the answer for version %s.", version)
        return 0

    async def has(self, version: str) -> bool:
        """Tell whether a version is already published.

        Args:
            version (str): Version asked about.

        Returns:
            bool: ``True`` when the index answers 200, ``False`` when it answers 404.

        Raises:
            SEHttpError: When the index answers any other status.
            SEHttpUnreachable: When the index cannot be reached.
        """
        address = self.release_url(version)
        self.logger.debug("Asking %s.", address)
        exchange = HttpExchangeFactory("GET", address, timeout_s=self.timeout_s, trust_env=True).create()
        await exchange.execute()
        if exchange.status == 200:
            self.logger.info("Version %s of %s is on %s.", version, self.name, self.url)
            return True
        if exchange.status == 404:
            self.logger.info("Version %s of %s is not on %s.", version, self.name, self.url)
            return False
        self.logger.error("The index %s answered %d.", self.url, exchange.status)
        raise SEHttpError(f"The index {self.url} answered {exchange.status}.", "Try again later.")


if __name__ == "__main__":
    sys.exit(PackageIndex.main())
