from __future__ import annotations

# Standard library imports
import asyncio
import hashlib
import platform
from http.client import HTTPException
from pathlib import Path
from urllib.request import urlopen

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult


class StandInCapture(Capture):
    """A capture of a running web application with no browser: it asks for the page over HTTP.

    Only the state ``normal`` can be reached. It writes a small file in place of the image.
    """

    def _get(self, target: str, timeout_s: int) -> None:
        with urlopen(target, timeout=timeout_s) as response:
            response.read()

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
        return None

    async def capture(self, request: CaptureRequest) -> CaptureResult:
        fits = self.capabilities()
        if request.kind not in fits.kinds or request.engine not in fits.engines or request.origin not in fits.origins:
            raise SECaptureUnsupportedInterfaceError("The interface is not supported.", "Use a web interface.")
        try:
            await asyncio.to_thread(self._get, request.target, request.timeout_s)
        except (OSError, HTTPException) as error:
            raise SECaptureTargetUnreachableError("The page cannot be opened.", "Check the address.") from error
        if request.state != "normal":
            raise SECaptureStateNotReachedError(f"The state {request.state} is not reached.", "Draw it by hand.")
        content = f"{request.screen} {request.state}\n".encode()
        Path(request.output).write_bytes(content)
        return CaptureResult(
            output=request.output,
            width_px=request.device.width_px,
            height_px=request.device.height_px,
            digest=f"sha256:{hashlib.sha256(content).hexdigest()}",
            browser="stand-in",
            system=platform.system().lower(),
            duration_ms=0,
        )

    async def close(self) -> None:
        return None
