from __future__ import annotations

# Standard library imports
import json
import struct
import zlib
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.screenshot.enums import ScreenshotReportFormat
from hscaffold.module.spec.screenshot.screenshot import SpecScreenshots
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.mockup.helpers import MockupProject


class ScreenshotProject(MockupProject):
    """A sample project in ``tmp_path``: two screens of three states, drawn on two devices in two themes.

    The ``backoffice`` web interface has the ``mobile`` device (390 by 844 pixels, ``mobile: true``) and the
    ``desktop`` device (800 by 600 pixels), and the themes ``light`` and ``dark``. Its 12 mock-ups exist, all of
    fictional data, and each styles ``prefers-color-scheme: dark``.
    """

    PAGE: ClassVar[str] = (
        '<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>{title}</title>\n'
        "<style>body {{ background: #ffffff; color: #101010; }}\n"
        "@media (prefers-color-scheme: dark) {{ body {{ background: #101010; color: #f0f0f0; }} }}</style>\n"
        "</head><body><h1>{title}</h1><p>Contact alex@example.test</p></body></html>\n"
    )
    DEVICES: ClassVar[Tuple[str, ...]] = ("mobile", "desktop")
    THEMES: ClassVar[Tuple[str, ...]] = ("light", "dark")
    STEMS: ClassVar[Tuple[str, ...]] = (MockupProject.FIRST, MockupProject.SECOND)
    SHOTS: ClassVar[str] = "docs/specs/04-ux/screenshots"
    MOBILE_WIDTH_PX: ClassVar[int] = 390

    def __init__(
        self,
        tmp_path: Path,
        gui: bool = True,
        interface: bool = True,
        kind: str = "web",
        engine: Optional[str] = None,
        folder: Optional[str] = None,
    ) -> None:
        super().__init__(tmp_path, gui=gui, interface=interface)
        config = (
            "project:\n  name: demo\nlanguages:\n- python\ngit:\n  host: github\n"
            "project-management:\n  tool: none\nai-tools: []\nmodules:\n  specs: true\n"
        )
        if gui:
            config += "gui:\n  states:\n" + "".join(f"  - {state}\n" for state in self.STATES)
            if folder is not None:
                config += f"  screenshots:\n    folder: {folder}\n"
            if interface:
                config += f"  interfaces:\n  - name: backoffice\n    kind: {kind}\n"
                if engine is not None:
                    config += f"    engine: {engine}\n"
                config += (
                    "    devices:\n    - name: mobile\n      width-px: 390\n      height-px: 844\n      mobile: true\n"
                    "    - name: desktop\n      width-px: 800\n      height-px: 600\n"
                    "    themes:\n    - light\n    - dark\n"
                )
            else:
                config += "  interfaces: []\n"
        (self.root / "harness.yaml").write_text(config, encoding="utf-8")
        self.shots = self.root / (folder if folder is not None else self.SHOTS)
        self.results: List[Dict[str, Optional[str]]] = []
        self.problems: List[str] = []
        if gui and interface:
            self.write_mockups()

    def _row(self, state: str, persona: str, stem: str, images: str) -> str:
        link = f"[{persona.upper()[:3]} Persona](../../../01-users/personas/{stem}.md)"
        entity = "[E-F6-01 Contact](../data/e-f6-01-contact.md)"
        return (
            f"| {state} | The {state} state | {link} | {entity} | Contact, active | mobile, desktop | {images} "
            "| specified |\n"
        )

    def write_mockups(self) -> None:
        """Write the 12 mock-ups, one per screen, state and device."""
        self.mockups.mkdir(parents=True, exist_ok=True)
        for stem in self.STEMS:
            for state in self.STATES:
                for device in self.DEVICES:
                    self.write_mockup(stem, state, device)

    def write_mockup(self, stem: str, state: str, device: str, extra: str = "") -> Path:
        """Write one mock-up whose title names it, with ``extra`` added to its body, and return it."""
        path = self.path(stem, state, device)
        path.write_text(self.PAGE.format(title=f"{stem} {state} {device}") + extra, encoding="utf-8")
        return path

    def name(self, stem: str, state: str, device: str, theme: str) -> str:
        """Return the file name of one screenshot."""
        return f"{stem}-{state}-{device}-{theme}.png"

    def names(self) -> List[str]:
        """Return the 24 file names the flow is expected to write, sorted."""
        return sorted(
            self.name(stem, state, device, theme)
            for stem in self.STEMS
            for state in self.STATES
            for device in self.DEVICES
            for theme in self.THEMES
        )

    def pngs(self) -> List[Path]:
        """Return every PNG file below the screenshots folder, sorted."""
        return sorted(self.shots.rglob("*.png")) if self.shots.exists() else []

    def written(self) -> bool:
        """Tell whether anything exists below the screenshots folder."""
        return self.shots.exists() and any(self.shots.rglob("*"))

    def manifest(self) -> Path:
        """Return the manifest file."""
        return self.shots / "gui-manifest.json"

    def entries(self) -> List[Dict[str, Optional[str]]]:
        """Return the entries of the manifest."""
        return list(json.loads(self.manifest().read_text(encoding="utf-8"))["entries"])

    def snapshot(self) -> Dict[str, Tuple[bytes, int]]:
        """Return the bytes and the modification time of every PNG and of the manifest, by name."""
        files = [*self.pngs(), self.manifest()]
        return {path.name: (path.read_bytes(), path.stat().st_mtime_ns) for path in files}

    def outcomes(self, outcome: str) -> List[str]:
        """Return the file names of the results with this outcome, sorted."""
        return sorted(Path(str(item["path"])).name for item in self.results if item["outcome"] == outcome)

    def size(self, path: Path) -> Tuple[int, int]:
        """Return the width and the height of a PNG file, read from its header."""
        data = path.read_bytes()
        width, height = struct.unpack(">II", data[16:24])
        return int(width), int(height)

    def first_pixel(self, path: Path) -> Tuple[int, int, int]:
        """Return the red, green and blue of the first pixel of an 8-bit RGB or RGBA PNG, decoded with ``zlib``."""
        data = path.read_bytes()
        position = 8
        idat = b""
        channels = 0
        while position < len(data):
            length, kind = struct.unpack(">I4s", data[position : position + 8])
            body = data[position + 8 : position + 8 + length]
            if kind == b"IHDR":
                assert body[8] == 8
                channels = {2: 3, 6: 4}[body[9]]
            if kind == b"IDAT":
                idat += body
            position += 12 + length
        raw = zlib.decompress(idat)
        assert channels
        return raw[1], raw[2], raw[3]

    def take(
        self,
        browser_path: Optional[str] = None,
        device: Optional[str] = None,
        theme: Optional[str] = None,
        force: bool = False,
        report_format: ScreenshotReportFormat = ScreenshotReportFormat.JSON,
    ) -> ExitCode:
        """Run the flow once on the project, and keep what it printed in ``output`` and, as JSON, in ``results``."""
        probe = TtyProbe(interactive=False)
        flow = SpecScreenshots(
            ScopeRoots(project=self.root, home=self.home),
            self.VERSION,
            device=device,
            theme=theme,
            force=force,
            report_format=report_format,
            browser_path=browser_path,
            console=TerminalConsole(probe=probe),
        )
        code = flow.screenshots()
        self.output = probe.output.getvalue()
        if report_format == ScreenshotReportFormat.JSON and self.output.lstrip().startswith("{"):
            report = json.loads(self.output)
            self.results = report["screenshots"]
            self.problems = report["problems"]
        return code
