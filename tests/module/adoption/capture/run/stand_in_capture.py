from __future__ import annotations

# Standard library imports
import hashlib
import platform
from logging import Logger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Union

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.adapter.capture.screen import ContentScreen
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import SECaptureError
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult


class StandInCapture(Capture):
    """A capture with no browser: each output gets the bytes or the error it was given.

    An error leaves a half-written staging file behind, as a real tool that fails late would.
    """

    PARTIAL: ClassVar[bytes] = b"half an image"

    def __init__(
        self,
        requests: Sequence[CaptureRequest],
        settings: Optional[CaptureSettings] = None,
        screen: Optional[ContentScreen] = None,
        logger: Optional[Logger] = None,
        answers: Optional[Dict[str, Union[bytes, SECaptureError]]] = None,
        initialize_error: Optional[SECaptureError] = None,
        close_error: Optional[SECaptureError] = None,
    ) -> None:
        super().__init__(requests, settings, screen, logger)
        self.answers: Dict[str, Union[bytes, SECaptureError]] = dict(answers or {})
        self.initialize_error = initialize_error
        self.close_error = close_error
        self.asked: List[str] = []
        self.initialized_count = 0
        self.closed_count = 0

    def capabilities(self) -> CaptureCapabilities:
        return CaptureCapabilities.model_validate(
            {
                "version_major": 1,
                "version_minor": 0,
                "kinds": [InterfaceKind.WEB],
                "engines": [InterfaceEngine.BROWSER],
                "origins": [CaptureOrigin.APPLICATION],
            }
        )

    async def initialize(self) -> None:
        self.initialized_count += 1
        if self.initialize_error is not None:
            raise self.initialize_error

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        self.asked.append(request.output)
        answer = self.answers[request.output]
        output = Path(request.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(answer, SECaptureError):
            output.write_bytes(self.PARTIAL)
            raise answer
        output.write_bytes(answer)
        return CaptureResult(
            output=request.output,
            width_px=request.device.width_px,
            height_px=request.device.height_px,
            digest=f"sha256:{hashlib.sha256(answer).hexdigest()}",
            browser="stand-in",
            system=platform.system().lower(),
            duration_ms=0,
        )

    async def close(self) -> None:
        self.closed_count += 1
        if self.close_error is not None:
            raise self.close_error
