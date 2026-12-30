from __future__ import annotations

# Standard library imports
import base64
import hashlib
import platform
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.render.render import MockupRender


class StandInDriver(Capture):
    """A third-party capture driver with no browser: it writes a 1x1 PNG and records every call.

    ``calls`` holds, for each ``capture`` or ``inspect``, the operation, the file written or opened and the
    ``base_url`` of the settings, so that a test can tell that this driver and no other ran.
    """

    PNG: ClassVar[bytes] = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
    )
    calls: ClassVar[List[Tuple[str, str, Optional[str]]]] = []

    def capabilities(self) -> CaptureCapabilities:
        return CaptureCapabilities.model_validate(
            {
                "version_major": 1,
                "version_minor": 1,
                "kinds": [InterfaceKind.DESKTOP, InterfaceKind.MOBILE, InterfaceKind.WEB],
                "engines": [InterfaceEngine.BROWSER],
                "origins": [CaptureOrigin.APPLICATION, CaptureOrigin.MOCK_UP],
            }
        )

    async def initialize(self) -> None:
        return None

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        self.calls.append(("capture", request.output, self.settings.base_url))
        Path(request.output).write_bytes(self.PNG)
        return CaptureResult(
            output=request.output,
            width_px=1,
            height_px=1,
            digest=f"sha256:{hashlib.sha256(self.PNG).hexdigest()}",
            browser="stand-in",
            system=platform.system().lower(),
            duration_ms=0,
        )

    async def inspect(self, path: Path, timeout_s: int = 30) -> MockupRender:
        self.calls.append(("inspect", str(path), self.settings.base_url))
        return MockupRender(path=str(path), console_errors=[], failed_requests=[], blocked_requests=[])

    async def close(self) -> None:
        return None
