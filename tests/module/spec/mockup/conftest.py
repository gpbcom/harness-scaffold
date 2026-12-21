from __future__ import annotations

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
