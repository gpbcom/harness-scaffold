from __future__ import annotations

import importlib.util
import os
import struct
import zlib
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Tuple

import pytest

from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from tests.extension.adapter.capture.playwright.playwright.stand_in_site import StandInSite


@pytest.fixture
def chromium() -> None:
    if importlib.util.find_spec("playwright") is None:
        pytest.skip("The playwright package is not installed, so no headless Chromium can run.")
    root = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or Path.home() / ".cache" / "ms-playwright")
    if not list(root.glob("chromium-*")) and not list(root.glob("chromium_headless_shell-*")):
        pytest.skip("Playwright's Chromium is not installed: run `playwright install chromium`.")


@pytest.fixture
def serve() -> Iterator[Callable[[Dict[str, Tuple[int, str]]], StandInSite]]:
    sites: List[StandInSite] = []

    def start(pages: Dict[str, Tuple[int, str]]) -> StandInSite:
        site = StandInSite(pages)
        site.listen()
        sites.append(site)
        return site

    yield start
    for site in sites:
        site.close()


@pytest.fixture
def make_request(tmp_path: Path) -> Callable[..., CaptureRequest]:
    def make(
        target: str,
        output: str = "shot.png",
        width_px: int = 800,
        height_px: int = 600,
        scale_factor: float = 1.0,
        mobile: bool = False,
        theme: str = "light",
        engine: str = "browser",
        kind: InterfaceKind = InterfaceKind.WEB,
        origin: CaptureOrigin = CaptureOrigin.MOCK_UP,
        timeout_s: int = 20,
    ) -> CaptureRequest:
        device = DeviceConfig.model_validate(
            {
                "name": "mobile" if mobile else "desktop",
                "width-px": width_px,
                "height-px": height_px,
                "scale-factor": scale_factor,
                "mobile": mobile,
            }
        )
        return CaptureRequest(
            interface="backoffice",
            kind=kind,
            engine=InterfaceEngine(engine),
            origin=origin,
            target=target,
            screen="s-f1-01-board",
            state="normal",
            device=device,
            theme=theme,
            locale="en-US",
            timezone="UTC",
            clock="2026-01-01T00:00:00Z",
            output=str(tmp_path / output),
            timeout_s=timeout_s,
        )

    return make


@pytest.fixture
def png_size() -> Callable[[Path], Tuple[int, int]]:
    def size(path: Path) -> Tuple[int, int]:
        data = path.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        width, height = struct.unpack(">II", data[16:24])
        return width, height

    return size


@pytest.fixture
def first_pixel() -> Callable[[Path], Tuple[int, ...]]:
    def pixel(path: Path) -> Tuple[int, ...]:
        data = path.read_bytes()
        depth, color_type = data[24], data[25]
        assert depth == 8
        channels = {2: 3, 6: 4}[color_type]
        position, idat = 8, b""
        while position < len(data):
            length, kind = struct.unpack(">I4s", data[position : position + 8])
            if kind == b"IDAT":
                idat += data[position + 8 : position + 8 + length]
            position += 12 + length
        row = zlib.decompress(idat)
        return tuple(row[1 : 1 + channels])

    return pixel


@pytest.fixture
def write_page(tmp_path: Path) -> Callable[[str, str, str], Path]:
    def write(name: str, body: str, head: str = "") -> Path:
        path = tmp_path / name
        path.write_text(
            f"<!doctype html><html><head><meta charset='utf-8'>{head}</head><body>{body}</body></html>",
            encoding="utf-8",
        )
        return path

    return write


@pytest.fixture
def plain_page(write_page: Callable[..., Path]) -> Path:
    return write_page("plain.html", "<h1>Board</h1><p>Contact alex@example.test</p>")


@pytest.fixture
def moving_page(write_page: Callable[..., Path]) -> Path:
    head = (
        "<style>@keyframes slide{from{margin-left:0}to{margin-left:300px}}"
        "#box{width:50px;height:50px;background:#36c;animation:slide 2s infinite alternate}</style>"
    )
    body = (
        "<div id='box'></div><input id='field' autofocus value='x'><p id='now'></p>"
        "<script>document.getElementById('now').textContent=String(Date.now())+' '+String(Math.random());"
        "document.getElementById('field').focus();</script>"
    )
    return write_page("moving.html", body, head)


@pytest.fixture
def themed_page(write_page: Callable[..., Path]) -> Path:
    head = (
        "<style>html,body{margin:0;height:100%;background:#ffffff}"
        "@media (prefers-color-scheme: dark){html,body{background:#000000}}</style>"
    )
    return write_page("themed.html", "<p>Themed</p>", head)


@pytest.fixture
def remote_page(write_page: Callable[..., Path]) -> Path:
    return write_page("remote.html", "<img src='https://example.com/x.png'><p>after</p>")


@pytest.fixture
def leaking_page(write_page: Callable[..., Path]) -> Path:
    return write_page("leaking.html", "<p>Contact jane.doe@acme-corp.com</p>")
