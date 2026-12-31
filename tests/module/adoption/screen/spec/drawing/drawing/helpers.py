from __future__ import annotations

# Standard library imports
import asyncio
import hashlib
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple

# Third-party imports
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.screen.inventory.inventory import ScreenInventory
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.module.adoption.screen.inventory.inventory import ScreenInventoryFile
from hscaffold.module.adoption.screen.spec.drawing.drawing import ScreenDrawing
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.document.icon.icon import DocumentIcons
from hscaffold.module.spec.coverage.file.file import SpecCoverageFile
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile
from tests.module.adoption.screen.spec.drawing.stand_in_tool import StandInDrawingTool
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject

RETRO = "docs/retro"
SHOTS = "docs/screenshots"
ROUTES = "src/routes.py"
OWNER = "F4"
SCREENS: Dict[str, List[str]] = {"/": ["normal"], "/users/": ["normal", "empty"]}
ONE_SCREEN: Dict[str, List[str]] = {"/": ["normal"]}
STATEMENT = f"Shown by the route (Proposed). Source: `{ROUTES}#L1`"
UNSOURCED = "The list can be sorted by name (Proposed)."
ABSENT_SOURCE = "The list can be exported (Proposed). Source: `src/absent.py#L1`"


class DrawingProject(CheckProject):
    """A sample application: specifications that pass the check, a route file, an inventory and screenshots."""

    SCREENS_FOLDER: ClassVar[str] = f"{CheckProject.FEATURE}/screens"
    FOLDERS: Dict[str, Tuple[str, str]] = {**CheckProject.FOLDERS, SCREENS_FOLDER: ("🖥️", "Screens")}

    def __init__(
        self,
        tmp_path: Path,
        screens: Optional[Dict[str, List[str]]] = None,
        gui: bool = True,
        owner: Optional[str] = OWNER,
        inventory: bool = True,
        shots: bool = True,
    ) -> None:
        super().__init__(tmp_path, with_config=False)
        self.tmp_path = tmp_path
        self.screens = dict(SCREENS if screens is None else screens)
        self.calls = tmp_path / "calls"
        self._write_config(gui, owner)
        self.write_routes("ROUTES = ['/', '/users/']\n")
        if inventory:
            self._write_inventory()
        if shots:
            self._write_shots()

    def _write_config(self, gui: bool, owner: Optional[str]) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [],
            "modules": {"specs": True},
            "specs": {"retro": {"folder": RETRO}},
        }
        if gui:
            interface: Dict[str, JsonValue] = {"name": "shop", "kind": "web"}
            if owner is not None:
                interface["screens-owner"] = owner
            data["gui"] = {
                "interfaces": [interface],
                "states": ["normal", "empty"],
                "screenshots": {"folder": SHOTS},
            }
        (self.root / "harness.yaml").write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    def _write_inventory(self) -> None:
        found = [
            {
                "interface": "shop",
                "kind": "web",
                "route": route,
                "origin": "route",
                "file": ROUTES,
                "line": 1,
                "pack": "python",
                "states": states,
                "accounts": ["clerk"],
            }
            for route, states in self.screens.items()
        ]
        ScreenInventoryFile(self.root, RETRO).write(ScreenInventory.model_validate({"screens": found}))

    def _write_shots(self) -> None:
        entries: List[ScreenshotEntry] = []
        for route, states in self.screens.items():
            name = route.strip("/") or "home"
            for state in states:
                path = f"{SHOTS}/application/{name}-{state}-desktop-light.png"
                data = b"\x89PNG\r\n\x1a\n" + path.encode("utf-8")
                (self.root / path).parent.mkdir(parents=True, exist_ok=True)
                (self.root / path).write_bytes(data)
                digest = "sha256:" + hashlib.sha256(data).hexdigest()
                entries.append(
                    ScreenshotEntry.model_validate(
                        {
                            "path": path,
                            "screen": f"shop-{name}",
                            "state": state,
                            "device": "desktop",
                            "theme": "light",
                            "sources": digest,
                            "width-px": 800,
                            "height-px": 600,
                            "digest": digest,
                            "browser": "chromium",
                            "system": "linux",
                            "origin": "application",
                            "account": "clerk",
                            "route": route,
                        }
                    )
                )
        files = ScreenshotManifestFile()
        files.write(files.path(self.root / SHOTS), ScreenshotManifest().with_entries(entries))

    def list_tool(self) -> None:
        """List one AI tool in ``ai-tools``, so that the routing has a tool for the stand-in.

        A project without a graphical interface is left as it is, and a tool already listed is not written again.
        """
        path = self.root / "harness.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if "gui" in data and not data["ai-tools"]:
            data["ai-tools"] = [{"id": "claude-code", "scope": "project"}]
            path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    def write_routes(self, text: str) -> None:
        (self.root / ROUTES).parent.mkdir(parents=True, exist_ok=True)
        (self.root / ROUTES).write_text(text, encoding="utf-8")

    def shot_paths(self) -> List[str]:
        return [path.relative_to(self.root).as_posix() for path in (self.root / SHOTS).rglob("*.png")]

    def pages(self) -> List[Path]:
        folder = self.docs / self.SCREENS_FOLDER
        return sorted(path for path in folder.glob("s-*.md") if not path.name.endswith(".proposal.md"))

    def coverage_cells(self) -> Dict[str, str]:
        return {row.item: row.covered_by for row in SpecCoverageFile(self.root, RETRO, OWNER).rows()}

    def specs_bytes(self) -> Dict[str, bytes]:
        return {
            path.relative_to(self.docs).as_posix(): path.read_bytes()
            for path in sorted(self.docs.rglob("*"))
            if path.is_file()
        }

    def stamps(self) -> Dict[str, Tuple[bytes, int]]:
        return {
            path.relative_to(self.root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }

    def tool(self, pages: Sequence[str], extra: str = "") -> StandInDrawingTool:
        return StandInDrawingTool(pages, self.calls, extra)


def headings() -> List[str]:
    """Give the level-two headings of the shipped screen template, as a page holds them."""
    template = (CheckProject.TEMPLATES / "gui-screen.md").read_text(encoding="utf-8")
    return [line for line in DocumentIcons().fill(template).splitlines() if line.startswith("## ")]


def a_body(extra: Optional[str] = None, statement: str = STATEMENT) -> str:
    """Build the sections of a screen page, every statement marked and sourced, with ``extra`` under Actions."""
    blocks: List[str] = []
    for heading in headings():
        words = DocumentHeading().words(heading)
        body = statement
        if words == "## States":
            rest = " | ".join([statement] * 7)
            body = (
                "| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
                f"| normal | {rest} |"
            )
        if words == "## Actions" and extra is not None:
            body = f"{body}\n\n{extra}"
        blocks.append(f"{heading}\n\n{body}\n")
    return "\n".join(blocks)


def draw(project: DrawingProject, tool: Optional[StandInDrawingTool]) -> Tuple[ScreenDrawing, ExitCode, str]:
    """Draw the screens of the project and give the drawing, its exit code and what it printed."""
    if tool is not None:
        project.list_tool()
    probe = TtyProbe(interactive=False)
    drawing = ScreenDrawing(project.root, TerminalConsole(probe=probe), adapter=tool)
    code = asyncio.run(drawing.draw_screens())
    return drawing, code, probe.output.getvalue()


def flat(text: str) -> str:
    """Drop every space and line break, so that the wrapping of the console changes nothing."""
    return "".join(text.split())
