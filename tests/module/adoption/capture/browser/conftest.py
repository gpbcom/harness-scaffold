from __future__ import annotations

import importlib.util
import os
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Tuple

import pytest

from tests.module.adoption.capture.browser.stand_in_site import StandInSite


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
