from __future__ import annotations

# Standard library imports
import asyncio
import hashlib
import socket
import sys
import time
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.screen.step.step import ScreenStep
from tests.module.adoption.screen.stand_in_capture import StandInCapture
from tests.module.lifecycle.tty import TtyProbe

RETRO = "docs/retro"
INVENTORY = f"{RETRO}/screen-inventory.json"
COVERAGE = f"{RETRO}/coverage/unowned.md"
ROUTES = ["/", "/users", "/settings"]

PAGES = """from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()


@app.get("/", response_class=HTMLResponse)
def home() -> HTMLResponse:
    return HTMLResponse("<h1>Home</h1>")


@app.get("/users", response_class=HTMLResponse)
def users() -> HTMLResponse:
    return HTMLResponse("<h1>Users</h1>")


@app.get("/settings", response_class=HTMLResponse)
def settings() -> HTMLResponse:
    return HTMLResponse("<h1>Settings</h1>")
"""

# The child listens on its own port, so that a test can tell on every system whether it is still alive.
CHILD = """import socket
import subprocess
import sys
import time

CHILD = (
    "import socket, time; server = socket.socket(); server.bind(('127.0.0.1', CHILD_PORT)); "
    "server.listen(); time.sleep(120)"
)
subprocess.Popen([sys.executable, "-c", CHILD], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
while True:
    try:
        socket.create_connection(("127.0.0.1", CHILD_PORT), 1).close()
        break
    except OSError:
        time.sleep(0.05)
"""

SERVE = """from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGES = {
    "/": '<a href="/users">Users</a> <a href="/settings">Settings</a>',
    "/users": '<a href="/help">Help</a>',
    "/settings": "<p>Settings</p>",
    "/help": '<a href="/">Home</a>',
}


class Pages(BaseHTTPRequestHandler):
    def do_GET(self):
        page = PAGES.get(self.path)
        self.send_response(404 if page is None else 200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write((page or "").encode("utf-8"))


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Pages).serve_forever()
"""

NEVER = """print("the application is still starting", flush=True)
time.sleep(120)
"""

MARK = """from pathlib import Path

Path("started.txt").write_text("started", encoding="utf-8")
"""


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return int(probe.getsockname()[1])


def is_stopped(port: int, wait_timeout_s: float = 10) -> bool:
    deadline = time.monotonic() + wait_timeout_s
    while time.monotonic() < deadline:
        try:
            socket.create_connection(("127.0.0.1", port), 1).close()
        except OSError:
            return True
        time.sleep(0.05)
    return False


def flat(text: str) -> str:
    """Drop every space and line break, so that the wrapping of the console changes nothing."""
    return "".join(text.split())


def a_command(script: str, *arguments: int) -> str:
    return " ".join([f'"{sys.executable}"', script, *(str(argument) for argument in arguments)])


def a_project(root: Path, child_port: int) -> None:
    child = CHILD.replace("CHILD_PORT", str(child_port))
    (root / "pages.py").write_text(PAGES, encoding="utf-8")
    (root / "serve.py").write_text(child + SERVE, encoding="utf-8")
    (root / "never.py").write_text(child + NEVER, encoding="utf-8")
    (root / "mark.py").write_text(MARK, encoding="utf-8")


def a_command_line_project(root: Path) -> None:
    (root / "tool.py").write_text('def main() -> None:\n    print("done")\n', encoding="utf-8")


def an_adoption(port: int, child_port: int) -> Dict[str, JsonValue]:
    return {
        "start-command": a_command("serve.py", port),
        "base-url": f"http://127.0.0.1:{port}",
        "start-timeout-s": 30,
    }


def an_account(name: str, credential_key: str, kind: Optional[str] = "test") -> Dict[str, JsonValue]:
    account: Dict[str, JsonValue] = {"name": name, "credential-key": credential_key}
    if kind is not None:
        account["kind"] = kind
    return account


def a_gui(adopt: Optional[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
    gui: Dict[str, JsonValue] = {"interfaces": [{"name": "shop", "kind": "web"}], "states": ["normal", "empty"]}
    if adopt is not None:
        gui["adopt"] = adopt
    return gui


def a_harness(root: Path, gui: Optional[Dict[str, JsonValue]]) -> None:
    data: Dict[str, JsonValue] = {
        "project": {"name": "acme-shop", "description": "The shop of Acme"},
        "languages": ["python"],
        "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
        "project-management": {"tool": "jira", "site": "https://acme.atlassian.net", "project": "PRJ"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
        "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": False},
        "specs": {"retro": {"folder": RETRO}},
    }
    if gui is not None:
        data["gui"] = gui
    (root / "harness.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def a_step(
    root: Path,
    capture: Callable[[Sequence[CaptureRequest]], Capture] = StandInCapture,
    environment: Optional[Dict[str, str]] = None,
) -> Tuple[ScreenStep, TtyProbe]:
    probe = TtyProbe()
    registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
    step = ScreenStep(
        AdoptState(root=root),
        TerminalConsole(probe=probe),
        registry,
        capture=capture,
        environment=environment or {},
    )
    return step, probe


def run(step: ScreenStep) -> None:
    asyncio.run(step.execute())


def a_recording_capture(recorded: List[CaptureRequest]) -> Callable[[Sequence[CaptureRequest]], Capture]:
    def build(requests: Sequence[CaptureRequest]) -> Capture:
        recorded.extend(requests)
        return StandInCapture(requests)

    return build


def snapshot(root: Path) -> Dict[str, str]:
    """Hash every file of the project but those of the retro folder."""
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
        if path.is_file() and not path.is_relative_to(root / RETRO)
    }
