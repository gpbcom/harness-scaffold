from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.spec.capture.browser.browser import BrowserCapture


class BrowserCaptureFactory(RunnableFactory[BrowserCapture]):
    """Factory that builds the headless browser capture.

    Attributes:
        requests (List[CaptureRequest]): The screenshots to take.
        executable (Optional[str]): The Chromium executable to launch, or ``None``.
        limit (int): The most captures that run at once.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        requests: Sequence[CaptureRequest],
        executable: Optional[str] = None,
        limit: int = 1,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            requests (Sequence[CaptureRequest]): The screenshots to take.
            executable (Optional[str]): The Chromium executable to launch, or ``None``.
            limit (int): The most captures that run at once.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.requests: List[CaptureRequest] = list(requests)
        self.executable = executable
        self.limit = limit
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> BrowserCapture:
        """Build a new capture over the requests.

        Returns:
            BrowserCapture: A new capture, not yet initialised.
        """
        self.logger.debug("Creating a capture over %d requests.", len(self.requests))
        return BrowserCapture(self.requests, self.executable, self.limit)
