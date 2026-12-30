from __future__ import annotations

# Standard library imports
from logging import Logger
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.adapter.capture.screen import ContentScreen
from hscaffold.model.extension.adapter.capture.exception import SECaptureUnavailableError
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.render.render import MockupRender


class StandInCapture(Capture):
    """A capture driver with no browser, whose ``inspect`` answers what the test scripted.

    Attributes:
        unavailable (bool): Whether ``initialize`` fails as a driver with no tool does.
        console_errors (List[str]): The console errors of every render.
        inspected (List[Tuple[Path, int]]): The path and the timeout of each ``inspect`` call, in order.
        closes (int): The number of ``close`` calls.
    """

    def __init__(
        self,
        requests: Sequence[CaptureRequest] = (),
        settings: Optional[CaptureSettings] = None,
        screen: Optional[ContentScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(requests, settings, screen, logger)
        self.unavailable = False
        self.console_errors: List[str] = []
        self.inspected: List[Tuple[Path, int]] = []
        self.closes = 0

    ############################
    # Publicly Exposed Methods #
    ############################

    def capabilities(self) -> CaptureCapabilities:
        raise NotImplementedError

    async def initialize(self) -> None:
        if self.unavailable:
            raise SECaptureUnavailableError("No tool is available.", "Install one.")

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        raise NotImplementedError

    async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender:
        self.inspected.append((path, timeout_s))
        return MockupRender(path=str(path), console_errors=self.console_errors)

    async def close(self) -> None:
        self.closes += 1
