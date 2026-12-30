from __future__ import annotations

# Standard library imports
from logging import Logger
from typing import Optional, Sequence

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.adapter.capture.screen import ContentScreen
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult


class StandInCapture(Capture):
    """A capture that captures nothing, and records what it was built with."""

    def __init__(
        self,
        requests: Sequence[CaptureRequest],
        settings: Optional[CaptureSettings] = None,
        screen: Optional[ContentScreen] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        super().__init__(requests, settings, screen, logger)
        self.given_settings = settings
        self.given_screen = screen
        self.given_logger = logger
        self.initialized = False

    def capabilities(self) -> CaptureCapabilities:
        return CaptureCapabilities.model_validate(
            {
                "version_major": 1,
                "version_minor": 1,
                "kinds": [InterfaceKind.WEB],
                "engines": [],
                "origins": [CaptureOrigin("mock-up")],
            }
        )

    async def initialize(self) -> None:
        self.initialized = True

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        return CaptureResult(
            output=request.output,
            width_px=1,
            height_px=1,
            digest="sha256:" + "0" * 64,
            browser="stand-in 1",
            system="linux",
            duration_ms=1,
        )

    async def close(self) -> None:
        return None
