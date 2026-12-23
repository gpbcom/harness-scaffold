from __future__ import annotations

# Standard library imports
import json
import shutil
import struct
import subprocess
import zlib
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.freshness.enums import FreshnessReportFormat
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.module.spec.freshness.freshness import SpecFreshness
from hscaffold.module.spec.mockup.file.file import MockupFile
from hscaffold.module.spec.mockup.source.source import MockupSources
from hscaffold.module.spec.mockup.state.state import ScreenStateReader
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile
from hscaffold.module.spec.screenshot.source.source import ScreenshotSources
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.screenshot.helpers import ScreenshotProject


class FreshnessProject(ScreenshotProject):
    """A sample project whose mock-ups, screenshots and manifest are fresh, built with no browser.

    Screen ``s-f6-01-board`` shows the entity E-F6-01 and screen ``s-f6-02-detail`` the entity E-F6-02, each with
    three states on the devices ``mobile`` and ``desktop``, in the themes ``light`` and ``dark``.
    """

    OWNER: ClassVar[str] = "f06"
    SIZES_PX: ClassVar[Dict[str, Dict[str, int]]] = {
        "mobile": {"width-px": 390, "height-px": 844},
        "desktop": {"width-px": 800, "height-px": 600},
    }
    ENTITIES: ClassVar[Dict[str, str]] = {
        ScreenshotProject.FIRST: "[E-F6-01 Contact](../data/e-f6-01-contact.md)",
        ScreenshotProject.SECOND: "[E-F6-02 Order](../data/e-f6-02-order.md)",
    }

    def __init__(self, tmp_path: Path, gui: bool = True, interface: bool = True, kind: str = "web") -> None:
        super().__init__(tmp_path, gui=gui, interface=interface, kind=kind)
        self.native = kind == "desktop"
        self.drawn = gui and interface
        (self.docs / self.FEATURE / "data" / "e-f6-02-order.md").write_text(
            "# E-F6-02 Order\n\n## Fields\n\n"
            "| Field | Type | Required | Rule | Example |\n| --- | --- | --- | --- | --- |\n"
            "| `number` | Text | Yes | Not empty | 42 |\n",
            encoding="utf-8",
        )
        self.freshen()

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, state: str, persona: str, stem: str, images: str) -> str:
        link = f"[{persona.upper()[:3]} Persona](../../../01-users/personas/{stem}.md)"
        screen = self.FIRST if persona == "U01" else self.SECOND
        return (
            f"| {state} | The {state} state | {link} | {self.ENTITIES[screen]} | Item, active | mobile, desktop "
            f"| {images} | specified |\n"
        )

    def _png(self, width: int, height: int) -> bytes:
        rows = (b"\x00" + b"\xff" * (3 * width)) * height
        data = b"\x89PNG\r\n\x1a\n"
        for kind, body in (
            (b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)),
            (b"IDAT", zlib.compress(rows)),
            (b"IEND", b""),
        ):
            data += struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))
        return data

    def _draw_mockup(self, state: ScreenState, device: str) -> Path:
        sources = MockupSources(self.root)
        fingerprint = sources.fingerprint(sources.paths(state, None, None))
        stem = Path(state.page).stem
        html = self.PAGE.format(title=f"{stem} {state.state} {device}")
        path = self.path(stem, state.state, device)
        path.parent.mkdir(parents=True, exist_ok=True)
        generated_by = f"hscaffold spec gui mockups (hscaffold {self.VERSION})"
        path.write_text(MockupFile().stamp(html, fingerprint, generated_by), encoding="utf-8")
        return path

    def _draw_screenshot(self, state: ScreenState, mockup: Path, device: str, theme: str) -> ScreenshotEntry:
        size = self.SIZES_PX[device]
        config = DeviceConfig.model_validate({"name": device, "mobile": device == "mobile", **size})
        capture = CaptureConfig.model_validate({})
        path = self.shot(Path(state.page).stem, state.state, device, theme)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(self._png(size["width-px"], size["height-px"]))
        return ScreenshotEntry(
            path=path.relative_to(self.root).as_posix(),
            screen=state.screen,
            state=state.state,
            device=device,
            theme=theme,
            sources=ScreenshotSources().digest(mockup, config, theme, capture),
            width_px=size["width-px"],
            height_px=size["height-px"],
            digest="sha256:" + "0" * 64,
            browser="chromium",
            system="linux",
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def freshen(self) -> None:
        """Draw every mock-up, screenshot and the manifest again from the pages as they are now."""
        shutil.rmtree(self.docs / "04-ux", ignore_errors=True)
        if not self.drawn:
            return
        states, _ = ScreenStateReader(self.root, self.FOLDER).states(self.STATES)
        entries: List[ScreenshotEntry] = []
        for state in states:
            if not state.has_images:
                continue
            for device in state.devices:
                mockup = self._draw_mockup(state, device)
                if not self.native:
                    entries += [self._draw_screenshot(state, mockup, device, theme) for theme in self.THEMES]
        if entries:
            ScreenshotManifestFile().write(self.manifest(), ScreenshotManifest().with_entries(entries))

    def shot(self, stem: str, state: str, device: str, theme: str) -> Path:
        """Return the file of one screenshot."""
        return self.shots / self.OWNER / self.name(stem, state, device, theme)

    def tree(self) -> Dict[str, bytes]:
        """Return the bytes of every file of the project, Git's own left out."""
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
        }

    def commit(self) -> None:
        """Make the project a Git repository whose one commit holds every file."""
        for arguments in (
            ["init", "-q"],
            ["config", "user.name", "Sample Author"],
            ["config", "user.email", "sample@example.com"],
            ["config", "core.autocrlf", "false"],
            ["add", "-A"],
            ["commit", "-q", "-m", "Initial commit"],
        ):
            subprocess.run(["git", *arguments], cwd=self.root, check=True, capture_output=True)

    def check(
        self,
        report_format: FreshnessReportFormat = FreshnessReportFormat.TEXT,
        root: Optional[Path] = None,
        folder: Optional[str] = None,
        screen: Optional[str] = None,
        changed: bool = False,
        base: Optional[str] = None,
    ) -> ExitCode:
        """Run the check once on the project, or on a copy of it, and keep what it printed in ``output``."""
        probe = TtyProbe(interactive=False)
        flow = SpecFreshness(
            ScopeRoots(project=root or self.root, home=self.home),
            self.VERSION,
            folder=folder,
            screen=screen,
            changed=changed,
            base=base,
            report_format=report_format,
            console=TerminalConsole(probe=probe),
        )
        code = flow.check()
        self.output = probe.output.getvalue()
        return code

    def findings(self) -> List[Dict[str, Optional[str]]]:
        """Return the findings of the last JSON report."""
        return list(json.loads(self.output)["findings"])
