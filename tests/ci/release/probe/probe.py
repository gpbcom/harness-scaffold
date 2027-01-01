from __future__ import annotations

# Standard library imports
from http.client import HTTPException
from logging import getLogger
from time import sleep
from typing import ClassVar, List
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class UrlProbe:
    """Whether web addresses answer a GET with a success status, each tried several times.

    Attributes:
        TRIES (ClassVar[int]): The default number of tries for one address.
        USER_AGENT (ClassVar[str]): The ``User-Agent`` header of every request.
        STATUS_MIN (ClassVar[int]): The lowest status of an answer.
        STATUS_MAX (ClassVar[int]): The highest status of an answer.
        tries (int): The most tries made for one address.
        wait_s (float): The wait between two tries.
        timeout_s (float): The time one request may take.
        logger (Logger): The logger of the probe.
    """

    TRIES: ClassVar[int] = 3
    USER_AGENT: ClassVar[str] = "hscaffold-release-check"
    STATUS_MIN: ClassVar[int] = 200
    STATUS_MAX: ClassVar[int] = 399

    def __init__(self, tries: int = TRIES, wait_s: float = 2.0, timeout_s: float = 10.0) -> None:
        """Set how often and how long an address is tried.

        Args:
            tries (int): The most tries made for one address, at least 1.
            wait_s (float): The wait between two tries, 0 or more.
            timeout_s (float): The time one request may take, above 0.

        Raises:
            ValueError: When a value is out of its bounds.
        """
        self.logger = getLogger(__name__)
        if tries < 1:
            self.logger.error("Invalid tries: %r.", tries)
            raise ValueError(
                f"Invalid tries: {tries!r}. "  # noqa: E501
                "Must be at least 1."
            )
        if wait_s < 0:
            self.logger.error("Invalid wait_s: %r.", wait_s)
            raise ValueError(
                f"Invalid wait_s: {wait_s!r}. "  # noqa: E501
                "Must be 0 or more."
            )
        if timeout_s <= 0:
            self.logger.error("Invalid timeout_s: %r.", timeout_s)
            raise ValueError(
                f"Invalid timeout_s: {timeout_s!r}. "  # noqa: E501
                "Must be above 0."
            )
        self.tries = tries
        self.wait_s = wait_s
        self.timeout_s = timeout_s

    ############################
    # Internal Helpers Methods #
    ############################

    def _attempt(self, url: str) -> bool:
        """Send one GET to an address, following redirects.

        Args:
            url (str): The address.

        Returns:
            bool: Whether the request ended with a status of an answer.

        Notes:
            - A timeout, a refused connection and an error status are all ``OSError``.
            - A malformed address or response is a failed try, never an exception.
        """
        try:
            request = Request(url, headers={"User-Agent": self.USER_AGENT})
            with urlopen(request, timeout=self.timeout_s) as response:
                status = response.status
        except HTTPError as error:
            error.close()
            self.logger.debug("%s answered with status %d.", url, error.code)
            return False
        except (OSError, HTTPException, ValueError) as error:
            self.logger.debug("%s did not answer: %s.", url, type(error).__name__)
            return False
        self.logger.debug("%s answered with status %s.", url, status)
        return status is not None and self.STATUS_MIN <= status <= self.STATUS_MAX

    ############################
    # Publicly Exposed Methods #
    ############################

    def answers(self, url: str) -> bool:
        """Try an address until it answers or its tries are spent.

        Args:
            url (str): The address.

        Returns:
            bool: Whether one try ended with a status from 200 to 399.
        """
        for number in range(1, self.tries + 1):
            if number > 1:
                sleep(self.wait_s)
            self.logger.debug("Try %d of %d for %s.", number, self.tries, url)
            if self._attempt(url):
                return True
        self.logger.warning("%s did not answer after %d tries.", url, self.tries)
        return False

    def silent(self, urls: List[str]) -> List[str]:
        """List the addresses that do not answer.

        Args:
            urls (List[str]): The addresses, which may repeat.

        Returns:
            List[str]: The distinct silent addresses, in first-seen order, each probed once.
        """
        silent = [url for url in dict.fromkeys(urls) if not self.answers(url)]
        self.logger.info("Probed the addresses, %d of them silent.", len(silent))
        return silent
