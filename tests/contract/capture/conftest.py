from __future__ import annotations

# Standard library imports
import importlib.util
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from typing import Callable, Dict, Iterator, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan
from tests.contract.capture.contract import CaptureContract


@pytest.fixture
def chromium() -> None:
    if importlib.util.find_spec("playwright") is None:
        pytest.skip("The playwright package is not installed, so no headless Chromium can run.")
    root = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or Path.home() / ".cache" / "ms-playwright")
    if not list(root.glob("chromium-*")) and not list(root.glob("chromium_headless_shell-*")):
        pytest.skip("Playwright's Chromium is not installed: run `playwright install chromium`.")


@pytest.fixture(params=Registry().names(RegistryKind.CAPTURE))
def driver(request: pytest.FixtureRequest) -> Callable[..., Capture]:
    """Build a new instance of one registered driver, given its ``executable`` and ``base_url`` settings."""
    if request.param == "playwright":
        request.getfixturevalue("chromium")
    implementation = Registry().get(RegistryKind.CAPTURE, request.param)

    def build(executable: Optional[str] = None, base_url: Optional[str] = None) -> Capture:
        return implementation([], CaptureSettings(executable=executable, base_url=base_url), PrivacyScan())

    return build


@pytest.fixture
def contract() -> CaptureContract:
    return CaptureContract()


@pytest.fixture
def pages(tmp_path: Path, contract: CaptureContract) -> Dict[str, str]:
    folder = tmp_path / "pages"
    folder.mkdir()
    written: Dict[str, str] = {}
    for name, content in contract.PAGES.items():
        path = folder / f"{name}.html"
        path.write_text(content, encoding="utf-8")
        written[name] = str(path)
    return written


@pytest.fixture
def application(tmp_path: Path) -> Iterator[str]:
    """Serve an empty folder on the loopback address, so that every path answers 404."""
    folder = tmp_path / "application"
    folder.mkdir()
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(folder)))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()
    thread.join()
