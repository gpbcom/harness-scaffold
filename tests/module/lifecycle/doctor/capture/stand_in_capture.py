from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult


class StandInCapture(Capture):
    """A capture that says it photographs only web interfaces shown by a browser."""

    def capabilities(self) -> CaptureCapabilities:
        return CaptureCapabilities.model_validate(
            {
                "version_major": 1,
                "version_minor": 1,
                "kinds": [InterfaceKind.WEB],
                "engines": [InterfaceEngine.BROWSER],
                "origins": [CaptureOrigin.MOCK_UP],
            }
        )

    async def initialize(self) -> None:
        return None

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
