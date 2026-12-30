from __future__ import annotations

# Standard library imports
import asyncio
import struct
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult


class CaptureContract:
    """The sample pages, constants and request builders every capture driver is checked with."""

    HEAD: ClassVar[str] = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
    )
    SECRET: ClassVar[str] = "contract-secret-token-9f8e7d6c"
    SECRET_VARIABLE: ClassVar[str] = "HSCAFFOLD_CONTRACT_SECRET"
    REMOTE_URL: ClassVar[str] = "https://remote.example.invalid/logo.png"
    EMAIL: ClassVar[str] = "jane.martin@gmail.com"
    PAGES: ClassVar[Dict[str, str]] = {
        "plain": f'{HEAD}<meta name="token" content="{SECRET}"></head><body><h1>Invoices</h1></body></html>',
        "theme": (
            f"{HEAD}<style>body {{ background: #ffffff; color: #000000; }}"
            " @media (prefers-color-scheme: dark) { body { background: #000000; color: #ffffff; } }"
            "</style></head><body><h1>Invoices</h1></body></html>"
        ),
        "remote": f'{HEAD}</head><body><h1>Invoices</h1><img src="{REMOTE_URL}" alt="Logo"></body></html>',
        "personal": f"{HEAD}</head><body><p>{EMAIL}</p><p>4111 1111 1111 1111</p></body></html>",
    }
    DATE_PATTERN: ClassVar[str] = r"\d{4}[-:/]\d{2}[-:/]\d{2}|\d{2}:\d{2}:\d{2}"
    DATED_CHUNKS: ClassVar[Tuple[str, ...]] = ("tEXt", "zTXt", "iTXt", "tIME", "eXIf")

    def device(self, width_px: int = 320, height_px: int = 480, scale_factor: float = 1.0) -> Dict[str, JsonValue]:
        return {"name": "sample", "width-px": width_px, "height-px": height_px, "scale-factor": scale_factor}

    def request(self, target: str, output: Path, **changes: JsonValue) -> CaptureRequest:
        data: Dict[str, JsonValue] = {
            "interface": "web-app",
            "kind": "web",
            "engine": "browser",
            "origin": "mock-up",
            "target": target,
            "screen": "S-F6-01",
            "state": "default",
            "device": self.device(),
            "theme": "light",
            "locale": "en-GB",
            "timezone": "Europe/London",
            "clock": "2026-01-01T09:00:00Z",
            "output": str(output),
            "timeout_s": 30,
        }
        data.update(changes)
        return CaptureRequest.model_validate(data)

    def png_size(self, path: Path) -> Tuple[int, int]:
        width, height = struct.unpack(">II", path.read_bytes()[16:24])
        return width, height

    def png_chunks(self, path: Path) -> List[Tuple[str, bytes]]:
        content = path.read_bytes()
        chunks: List[Tuple[str, bytes]] = []
        position = 8
        while position < len(content):
            (length,) = struct.unpack(">I", content[position : position + 4])
            name = content[position + 4 : position + 8].decode("ascii")
            chunks.append((name, content[position + 8 : position + 8 + length]))
            position += length + 12
        return chunks

    def capture(self, driver: Capture, *requests: CaptureRequest) -> List[CaptureResult]:
        return asyncio.run(self.captured(driver, *requests))

    async def captured(self, driver: Capture, *requests: CaptureRequest) -> List[CaptureResult]:
        try:
            await driver.initialize()
            return [await driver.capture(request) for request in requests]
        finally:
            await driver.close()
