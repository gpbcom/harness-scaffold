from __future__ import annotations

# Standard library imports
import asyncio
import hashlib
import json
import socket
import sys
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Sequence, Set, Tuple

# Third-party imports
import psutil
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.adoption.state.state import AdoptState
from hscaffold.module.adoption.capture.step.step import AdoptCaptureStep
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile
from tests.module.lifecycle.tty import TtyProbe

RETRO = "docs/retro"
SHOTS = "docs/screenshots"
MANIFEST = f"{SHOTS}/gui-manifest.json"
APPLICATION = "app"
MARKER = "started.txt"
LEAKED = "jane.doe@acme-corp.com"
LEAK_ROUTE = "/leak/"
MISSING_ROUTE = "/missing/"
DEVICES = ["desktop", "phone"]
THEMES = ["light", "dark"]
SCREENS: Dict[str, List[str]] = {"/": ["normal"], "/settings/": ["normal"], "/users/": ["normal", "empty"]}
CREDENTIALS = {"SHOP_CLERK_PASSWORD": "Zq7-clerk-password-Vx2", "SHOP_AUDITOR_TOKEN": "tok-Kp9aUd1t0rT0ken"}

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


def a_server_command(port: int) -> str:
    return f'"{sys.executable}" -m http.server {port} --bind 127.0.0.1 --directory {APPLICATION}'


def a_marking_command() -> str:
    return f'"{sys.executable}" mark.py'


def a_page(root: Path, route: str, body: str) -> None:
    folder = root / APPLICATION / route.strip("/")
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_text(
        f"<!doctype html><html><head><meta charset='utf-8'></head><body>{body}</body></html>", encoding="utf-8"
    )


def an_application(root: Path, leak: bool = False) -> None:
    a_page(root, "/", "<h1>Home</h1>")
    a_page(root, "/settings/", "<h1>Settings</h1>")
    a_page(root, "/users/", "<h1>Users</h1>")
    if leak:
        a_page(root, LEAK_ROUTE, f"<p>Contact {LEAKED}</p>")
    (root / "mark.py").write_text(MARK, encoding="utf-8")


def an_account(name: str, credential_key: str, kind: Optional[str] = "test") -> Dict[str, JsonValue]:
    account: Dict[str, JsonValue] = {"name": name, "credential-key": credential_key}
    if kind is not None:
        account["kind"] = kind
    return account


def an_adoption(
    port: int, command: Optional[str] = None, accounts: Optional[List[Dict[str, JsonValue]]] = None
) -> Dict[str, JsonValue]:
    if accounts is None:
        accounts = [an_account("clerk", "SHOP_CLERK_PASSWORD"), an_account("auditor", "SHOP_AUDITOR_TOKEN")]
    return {
        "start-command": command or a_server_command(port),
        "base-url": f"http://127.0.0.1:{port}",
        "start-timeout-s": 30,
        "accounts": list(accounts),
    }


def a_gui(adopt: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
    devices: List[JsonValue] = [
        {"name": DEVICES[0], "width-px": 800, "height-px": 600},
        {"name": DEVICES[1], "width-px": 360, "height-px": 640, "mobile": True},
    ]
    return {
        "interfaces": [{"name": "shop", "kind": "web", "devices": devices, "themes": list(THEMES)}],
        "states": ["normal", "empty"],
        "screenshots": {"folder": SHOTS},
        "adopt": adopt,
    }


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


def an_inventory(root: Path, screens: Dict[str, List[str]]) -> None:
    """Write the inventory as T7.08 does, every screen reached by the account ``clerk``."""
    found = [
        {
            "interface": "shop",
            "kind": "web",
            "route": route,
            "origin": "link",
            "states": states,
            "accounts": ["clerk"],
        }
        for route, states in screens.items()
    ]
    ScreenInventoryFile(root, RETRO).write(ScreenInventory.model_validate({"screens": found}))


def a_project(root: Path, port: int, screens: Optional[Dict[str, List[str]]] = None, leak: bool = False) -> None:
    an_application(root, leak=leak)
    a_harness(root, a_gui(an_adoption(port)))
    an_inventory(root, SCREENS if screens is None else screens)


def expected_shots(screens: Dict[str, List[str]]) -> Set[Tuple[str, str, str, str]]:
    return {
        (route, state, device, theme)
        for route, states in screens.items()
        for state in states
        for device in DEVICES
        for theme in THEMES
    }


def a_step(root: Path) -> Tuple[AdoptCaptureStep, TtyProbe]:
    probe = TtyProbe()
    registry = Registry([LanguagePack.CONTRACT, GitHostAdapter.CONTRACT])
    return AdoptCaptureStep(AdoptState(root=root), TerminalConsole(probe=probe), registry), probe


def run(step: AdoptCaptureStep) -> None:
    asyncio.run(step.execute())


def cancel_at_the_first_screenshot(step: AdoptCaptureStep, root: Path) -> bool:
    """Cancel the run once a first image is on disk, and say whether the cancellation came out of it."""

    async def cancel() -> bool:
        task = asyncio.create_task(step.execute())
        deadline = time.monotonic() + 60
        while not images(root) and not task.done() and time.monotonic() < deadline:
            await asyncio.sleep(0.01)
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            return True
        return False

    return asyncio.run(cancel())


def images(root: Path) -> List[Path]:
    return sorted((root / SHOTS).rglob("*.png"))


def staging_files(root: Path) -> List[Path]:
    return [path for path in (root / SHOTS).rglob("*") if path.name.startswith(".")]


def entries(root: Path) -> List[Dict[str, JsonValue]]:
    manifest = json.loads((root / MANIFEST).read_text(encoding="utf-8"))
    return list(manifest["entries"])


def snapshot(folder: Path) -> Dict[str, str]:
    return {
        path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def descendants() -> List[psutil.Process]:
    return psutil.Process().children(recursive=True)


@contextmanager
def watched_processes() -> Iterator[Dict[int, Tuple[psutil.Process, str]]]:
    """Record every process started below this one while the block runs, with its name and command line."""
    seen: Dict[int, Tuple[psutil.Process, str]] = {}
    before = {process.pid for process in descendants()}
    stop = threading.Event()

    def sample() -> None:
        lines: Dict[int, List[str]] = {}
        while not stop.is_set():
            for process in descendants():
                if process.pid in before:
                    continue
                try:
                    line = " ".join([process.name(), *process.cmdline()]).lower()
                    known = lines.setdefault(process.pid, [])
                    if line not in known:
                        known.append(line)
                    seen[process.pid] = (process, " ".join(known))
                except psutil.Error:
                    continue
            stop.wait(0.01)

    sampler = threading.Thread(target=sample)
    sampler.start()
    try:
        yield seen
    finally:
        stop.set()
        sampler.join()


def is_alive(process: psutil.Process) -> bool:
    try:
        return process.is_running() and process.status() != psutil.STATUS_ZOMBIE
    except psutil.Error:
        return False


def survivors(processes: Sequence[psutil.Process], wait_timeout_s: float = 10) -> List[int]:
    deadline = time.monotonic() + wait_timeout_s
    alive = [process for process in processes if is_alive(process)]
    while alive and time.monotonic() < deadline:
        time.sleep(0.05)
        alive = [process for process in alive if is_alive(process)]
    return [process.pid for process in alive]
