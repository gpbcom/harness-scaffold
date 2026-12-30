from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple, Union

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.capture.exception import SECaptureError
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.capture.run.run import ApplicationCaptureRun
from hscaffold.module.spec.screenshot.file.file import ScreenshotFile
from tests.module.adoption.capture.run.stand_in_capture import StandInCapture
from tests.module.adoption.capture.run.stand_in_factory import StandInCaptureFactory

FOLDER = "docs/screenshots"
BASE_URL = "http://127.0.0.1:8000"
SOURCES = "sha256:" + "ab" * 32


def a_png(name: str) -> bytes:
    return f"png of {name}".encode()


def a_shot(screen: str, account: Optional[str] = "clerk") -> ApplicationShot:
    return ApplicationShot(
        path=f"{FOLDER}/shop/{screen}-normal-desktop-light.png",
        screen=screen,
        route=f"/{screen}/",
        state="normal",
        account=account,
        interface="shop",
        device="desktop",
        theme="light",
        sources=SOURCES,
    )


def a_request(root: Path, shot: ApplicationShot) -> CaptureRequest:
    return CaptureRequest.model_validate(
        {
            "interface": shot.interface,
            "kind": "web",
            "engine": "browser",
            "origin": "application",
            "target": f"{BASE_URL}{shot.route}",
            "screen": shot.screen,
            "state": shot.state,
            "device": {"name": shot.device, "width-px": 800, "height-px": 600},
            "theme": shot.theme,
            "locale": "en-GB",
            "timezone": "UTC",
            "clock": "2026-01-01T09:00:00Z",
            "output": str(ScreenshotFile().staging(root / shot.path)),
            "timeout-s": 30,
        }
    )


def a_capture(
    root: Path,
    shots: Sequence[ApplicationShot],
    answers: Sequence[Union[bytes, SECaptureError]],
    initialize_error: Optional[SECaptureError] = None,
    close_error: Optional[SECaptureError] = None,
) -> StandInCapture:
    requests = [a_request(root, shot) for shot in shots]
    by_output: Dict[str, Union[bytes, SECaptureError]] = {
        request.output: answer for request, answer in zip(requests, answers, strict=True)
    }
    return StandInCapture(requests, answers=by_output, initialize_error=initialize_error, close_error=close_error)


def a_run(root: Path, shots: Sequence[ApplicationShot], capture: StandInCapture) -> ApplicationCaptureRun:
    return ApplicationCaptureRun(
        root, FOLDER, shots, capture.requests, BASE_URL, factory=StandInCaptureFactory(capture)
    )


def executed(
    root: Path, shots: Sequence[ApplicationShot], answers: Sequence[Union[bytes, SECaptureError]]
) -> Tuple[ApplicationCaptureRun, StandInCapture]:
    capture = a_capture(root, shots, answers)
    run = a_run(root, shots, capture)
    asyncio.run(run.execute())
    return run, capture


def manifest_path(root: Path) -> Path:
    return root / FOLDER / "gui-manifest.json"


def rows(root: Path) -> List[Dict[str, JsonValue]]:
    return list(json.loads(manifest_path(root).read_text(encoding="utf-8"))["entries"])


def images(root: Path) -> List[str]:
    """The screenshots on disk, staging files left out, relative to the project."""
    return sorted(
        path.relative_to(root).as_posix() for path in root.rglob("*.png") if not path.name.endswith(".staging.png")
    )


def staging_files(root: Path) -> List[Path]:
    return sorted(root.rglob("*.staging.png"))
