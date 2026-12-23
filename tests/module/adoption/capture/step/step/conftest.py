from __future__ import annotations

# Standard library imports
import importlib.util
import os
from pathlib import Path
from typing import Iterator

# Third-party imports
import keyring
import pytest

# First-party imports
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring
from tests.module.adoption.capture.step.step.helpers import CREDENTIALS, free_port


@pytest.fixture(autouse=True)
def _empty_keyring() -> Iterator[None]:
    previous = keyring.get_keyring()
    keyring.set_keyring(StandInKeyring())
    yield
    keyring.set_keyring(previous)


@pytest.fixture(autouse=True)
def _credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    for name, value in CREDENTIALS.items():
        monkeypatch.setenv(name, value)


@pytest.fixture
def chromium() -> None:
    if importlib.util.find_spec("playwright") is None:
        pytest.skip("The playwright package is not installed, so no headless Chromium can run.")
    root = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or Path.home() / ".cache" / "ms-playwright")
    if not list(root.glob("chromium-*")) and not list(root.glob("chromium_headless_shell-*")):
        pytest.skip("Playwright's Chromium is not installed: run `playwright install chromium`.")


@pytest.fixture
def port() -> int:
    return free_port()
