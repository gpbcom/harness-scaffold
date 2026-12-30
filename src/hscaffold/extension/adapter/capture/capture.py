from __future__ import annotations

# Standard library imports
import asyncio
from abc import ABC, abstractmethod
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Union

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.extension.adapter.capture.screen import ContentScreen
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.render.render import MockupRender


class Capture(AsyncRunnable, ABC):
    """The capture interface (I-T12-01): photographs screens, one request after the other or several at once.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): The major version the registry reads.
        VERSION_MAJOR (ClassVar[int]): The major version of the interface.
        VERSION_MINOR (ClassVar[int]): The minor version of the interface.
        INSPECT_TIMEOUT_S (ClassVar[int]): The seconds a mock-up file is given to open by default.
        requests (List[CaptureRequest]): The screenshots to take, in order.
        settings (CaptureSettings): The settings of the capture.
        limit (int): The most captures that run at once, at least 1.
        screen (Optional[ContentScreen]): What refuses a page with real-looking personal data.
        outcomes (List[Union[CaptureResult, SECaptureError]]): One outcome per request, empty until ``run`` ends.
        logger (Logger): Logger instance.

    Notes:
        - Version 1.1 adds the optional operation ``inspect``.
        - **An ``SECaptureUnavailableError`` is never kept as an outcome**: it ends the run.
    """

    INTERFACE_VERSION: ClassVar[str] = "1"
    VERSION_MAJOR: ClassVar[int] = 1
    VERSION_MINOR: ClassVar[int] = 1
    INSPECT_TIMEOUT_S: ClassVar[int] = 30

    def __init__(
        self,
        requests: Sequence[CaptureRequest],
        settings: Optional[CaptureSettings] = None,
        screen: Optional[ContentScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the capture.

        Args:
            requests (Sequence[CaptureRequest]): The screenshots to take, in order.
            settings (Optional[CaptureSettings]): The settings of the capture. The defaults are used when omitted.
            screen (Optional[ContentScreen]): What refuses a page with real-looking personal data.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.requests: List[CaptureRequest] = list(requests)
        self.settings: CaptureSettings = settings if settings else CaptureSettings()
        self.limit: int = self.settings.limit
        self.screen: Optional[ContentScreen] = screen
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

    async def inspect(self, path: Path, timeout_s: int = INSPECT_TIMEOUT_S) -> MockupRender:
        """Open a mock-up file and report its console errors and failed requests.

        Args:
            path (Path): The mock-up file.
            timeout_s (int): The seconds the file is given to open.

        Returns:
            MockupRender: What opening the file showed.

        Raises:
            SECaptureUnsupportedInterfaceError: Always here: a driver that inspects mock-ups overrides this.
        """
        self.logger.error("This capture driver cannot inspect %s within %d s.", path, timeout_s)
        raise SECaptureUnsupportedInterfaceError(
            "This capture driver cannot open a mock-up file.",
            "Use a capture driver that inspects mock-ups, such as playwright.",
        )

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
