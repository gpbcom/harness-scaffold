from __future__ import annotations

# Standard library imports
import asyncio
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Union

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.module.spec.capture.exception import SECaptureError, SECaptureUnavailableError


class Capture(AsyncRunnable, ABC):
    """The capture interface (I-T12-01): photographs screens, one request after the other or several at once.

    Attributes:
        VERSION_MAJOR (ClassVar[int]): The major version of the interface.
        VERSION_MINOR (ClassVar[int]): The minor version of the interface.
        requests (List[CaptureRequest]): The screenshots to take, in order.
        limit (int): The most captures that run at once, at least 1.
        outcomes (List[Union[CaptureResult, SECaptureError]]): One outcome per request, empty until ``run`` ends.
        logger (Logger): Logger instance.

    Notes:
        - **An ``SECaptureUnavailableError`` is never kept as an outcome**: it ends the run.
    """

    VERSION_MAJOR: ClassVar[int] = 1
    VERSION_MINOR: ClassVar[int] = 0

    def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None:
        """Create the capture.

        Args:
            requests (Sequence[CaptureRequest]): The screenshots to take, in order.
            limit (int): The most captures that run at once. A value below 1 becomes 1.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.requests: List[CaptureRequest] = list(requests)
        self.limit: int = max(1, limit)
        self.outcomes: List[Union[CaptureResult, SECaptureError]] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _attempt(
        self, semaphore: asyncio.Semaphore, request: CaptureRequest
    ) -> Union[CaptureResult, SECaptureError]:
        """Capture one request once a place is free, and keep its error as its outcome.

        Args:
            semaphore (asyncio.Semaphore): The semaphore that holds ``limit`` places.
            request (CaptureRequest): The request to capture.

        Returns:
            Union[CaptureResult, SECaptureError]: The result, or the capture error it raised.

        Raises:
            SECaptureUnavailableError: If no tool is available, which is not kept.
        """
        async with semaphore:
            try:
                result = await self.capture(request)
            except SECaptureUnavailableError:
                self.logger.error("The capture of %s is unavailable.", request.output)
                raise
            except SECaptureError as error:
                self.logger.warning("The capture of %s failed: %s.", request.output, type(error).__name__)
                return error
        self.logger.debug("Captured %s.", request.output)
        return result

    ############################
    # Publicly Exposed Methods #
    ############################

    @abstractmethod
    def capabilities(self) -> CaptureCapabilities:
        """Describe what this tool can photograph.

        Returns:
            CaptureCapabilities: The version, kinds, engines, origins and features.
        """

    @abstractmethod
    async def capture(self, request: CaptureRequest) -> CaptureResult:
        """Take one screenshot.

        Args:
            request (CaptureRequest): What to photograph and how.

        Returns:
            CaptureResult: The file written and what is known of it.
        """

    async def run(self) -> None:
        """Capture every request, at most ``limit`` at once, and keep the outcomes in the order of the requests.

        Raises:
            SECaptureUnavailableError: If no tool is available to capture.
        """
        semaphore = asyncio.Semaphore(self.limit)
        self.logger.debug("Capturing %d requests, %d at once.", len(self.requests), self.limit)
        outcomes = await asyncio.gather(*(self._attempt(semaphore, request) for request in self.requests))
        self.outcomes.extend(outcomes)
        self.logger.info("Captured %d requests.", len(self.outcomes))
