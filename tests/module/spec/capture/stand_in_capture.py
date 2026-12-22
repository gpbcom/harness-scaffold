from __future__ import annotations

import asyncio
from logging import Logger
from typing import Optional, Sequence

import hscaffold.module.spec.capture.exception as errors
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.module.spec.capture.capture import Capture


class StandInCapture(Capture):
    """A capture that captures nothing: it returns a fixed result, or raises the error its request's screen names.

    A screen named after an error class (``SECaptureTimeoutError``) raises it. A screen that starts with ``slow``
    takes longer than the others. ``peak`` is the most captures that ran at once.
    """

    DELAY_S = 0.01
    SLOW_DELAY_S = 0.08

    def __init__(self, requests: Sequence[CaptureRequest], limit: int = 1, logger: Optional[Logger] = None) -> None:
        super().__init__(requests, limit, logger)
        self.running = 0
        self.peak = 0

    def capabilities(self) -> CaptureCapabilities:
        return CaptureCapabilities.model_validate(
            {
                "version_major": 1,
                "version_minor": 0,
                "kinds": [InterfaceKind.WEB],
                "engines": [],
                "origins": [CaptureOrigin("mock-up")],
            }
        )

    async def initialize(self) -> None:
        return None

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        self.running += 1
        self.peak = max(self.peak, self.running)
        try:
            await asyncio.sleep(self.SLOW_DELAY_S if request.screen.startswith("slow") else self.DELAY_S)
            if request.screen.startswith("SE"):
                raise getattr(errors, request.screen)("The cause.", "The action.")
            return CaptureResult(
                output=request.output,
                width_px=1,
                height_px=1,
                digest="sha256:" + "0" * 64,
                browser="stand-in 1",
                system="linux",
                duration_ms=1,
            )
        finally:
            self.running -= 1

    async def close(self) -> None:
        return None
