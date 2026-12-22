from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from typing import Callable

import pytest


@pytest.fixture
def chromium() -> None:
    if importlib.util.find_spec("playwright") is None:
        pytest.skip("The playwright package is not installed, so no headless Chromium can run.")
    root = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or Path.home() / ".cache" / "ms-playwright")
    if not list(root.glob("chromium-*")) and not list(root.glob("chromium_headless_shell-*")):
        pytest.skip("Playwright's Chromium is not installed: run `playwright install chromium`.")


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
