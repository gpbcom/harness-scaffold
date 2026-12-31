from __future__ import annotations

import os
import sys
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def chromium() -> str:
    """Skip the tests that open a mock-up when Playwright's Chromium is not installed, else give its path."""
    if find_spec("playwright") is None:
        pytest.skip("Playwright is not installed, so no mock-up can be opened in a browser.")
    sync_api = import_module("playwright.sync_api")
    with sync_api.sync_playwright() as playwright:
        executable = Path(playwright.chromium.executable_path)
    if not executable.is_file():
        pytest.skip("Playwright's Chromium is not installed: run `playwright install chromium` to run this test.")
    return str(executable)


@pytest.fixture(autouse=True)
def user_home(tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Give each test its own user home, so that the calls of the agents write nothing in the real one.

    The browsers of Playwright are found below the real home, so their folder is named before the home moves.
    """
    caches = {"linux": Path(".cache"), "darwin": Path("Library/Caches")}
    if "PLAYWRIGHT_BROWSERS_PATH" not in os.environ and sys.platform in caches:
        monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", str(Path.home() / caches[sys.platform] / "ms-playwright"))
    home = tmp_path_factory.mktemp("user-home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    return home
