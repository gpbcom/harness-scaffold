from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.mockup.enums import MockupReportFormat
from hscaffold.module.spec.mockup.mockup import SpecMockups
from tests.module.lifecycle.tty import TtyProbe


class MockupProject:
    """A sample project in ``tmp_path``: two screens of three states, their persona and their entity.

    Screen ``s-f6-01-board`` is seen by persona U01 and screen ``s-f6-02-detail`` by persona U02, both on the
    ``desktop`` device of the ``backoffice`` web interface, and both show the entity E-F6-01 with the fields
    ``name``, ``email`` and ``status``.
    """

    VERSION: ClassVar[str] = "1.2.3"
    CLEAN_HTML: ClassVar[str] = (
        "<!DOCTYPE html>\n<html><head><title>Board</title></head>"
        "<body><h1>Board</h1><p>Contact alex@example.test</p></body></html>\n"
    )
    LEAKING_HTML: ClassVar[str] = (
        "<!DOCTYPE html>\n<html><head><title>Board</title></head>"
        "<body><h1>Board</h1><p>Contact jane.doe@acme-corp.com</p></body></html>\n"
    )
    STATES: ClassVar[Tuple[str, ...]] = ("normal", "empty", "error")
    FOLDER: ClassVar[str] = "docs/specs"
    FEATURE: ClassVar[str] = "02-functional/f06-pipeline"
    MOCKUPS: ClassVar[str] = "docs/specs/04-ux/mockups/f06/states"
    FIRST: ClassVar[str] = "s-f6-01-board"
    SECOND: ClassVar[str] = "s-f6-02-detail"
    HEADER: ClassVar[str] = (
        "| State | What it shows | Personas | Entities | Entity states | Devices | Images | Source |\n"
        "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
    )

    def __init__(self, tmp_path: Path, gui: bool = True, interface: bool = True, ai_tools: bool = True) -> None:
        self.root = tmp_path / "project"
        self.home = tmp_path / "home"
        self.root.mkdir()
        self.home.mkdir()
        self.output = ""
        config = (
            "project:\n  name: demo\nlanguages:\n- python\ngit:\n  host: github\n"
            "project-management:\n  tool: none\n"
            + ("ai-tools:\n- id: claude-code\n  scope: project\n" if ai_tools else "ai-tools: []\n")
            + "modules:\n  specs: true\n"
        )
        if gui:
            config += "gui:\n  states:\n" + "".join(f"  - {state}\n" for state in self.STATES)
            if interface:
                config += (
                    "  interfaces:\n  - name: backoffice\n    kind: web\n    devices:\n    - desktop\n    - mobile\n"
                )
            else:
                config += "  interfaces: []\n"
        (self.root / "harness.yaml").write_text(config, encoding="utf-8")
        self.write_persona("u01-alex", "Alex")
        self.write_persona("u02-sam", "Sam")
        self.write_entity()
        self.write_screen(self.FIRST, "U01", "u01-alex")
        self.write_screen(self.SECOND, "U02", "u02-sam")

    @property
    def docs(self) -> Path:
        """Return the specifications folder."""
        return self.root / self.FOLDER

    @property
    def mockups(self) -> Path:
        """Return the folder of the state mock-ups of the capability F6."""
        return self.root / self.MOCKUPS

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, state: str, persona: str, stem: str, images: str) -> str:
        link = f"[{persona.upper()[:3]} Persona](../../../01-users/personas/{stem}.md)"
        entity = "[E-F6-01 Contact](../data/e-f6-01-contact.md)"
        return (
            f"| {state} | The {state} state | {link} | {entity} | Contact, active | desktop | {images} | specified |\n"
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def write_persona(self, stem: str, name: str, extra: str = "") -> Path:
        """Write one persona page and return it."""
        path = self.docs / "01-users" / "personas" / f"{stem}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"# {stem[:3].upper()} {name}\n\nA fictional person. {extra}\n", encoding="utf-8")
        return path

    def write_entity(self) -> Path:
        """Write the entity page E-F6-01 with the fields name, email and status, and return it."""
        path = self.docs / self.FEATURE / "data" / "e-f6-01-contact.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "# E-F6-01 Contact\n\n## Fields\n\n"
            "| Field | Type | Required | Rule | Example |\n| --- | --- | --- | --- | --- |\n"
            "| `name` | Text | Yes | Not empty | Alex Martin |\n"
            "| `email` | Text | Yes | An address | alex@example.test |\n"
            "| `status` | Name | Yes | One of the statuses | active |\n",
            encoding="utf-8",
        )
        return path

    def write_screen(
        self, stem: str, persona: str, persona_stem: str, images: Optional[Dict[str, str]] = None, states: bool = True
    ) -> Path:
        """Write one screen page whose three states are drawn unless ``images`` says otherwise, and return it."""
        number = stem.split("-")[2]
        path = self.docs / self.FEATURE / "screens" / f"{stem}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        text = f"# S-F6-{number} Screen {number}\n\n## Purpose\n\nShow the contacts.\n\n"
        if states:
            rows = "".join(
                self._row(state, persona, persona_stem, (images or {}).get(state, "generated")) for state in self.STATES
            )
            text += f"## States\n\n{self.HEADER}{rows}\n"
        text += "## Open questions\n\nNone.\n"
        path.write_text(text, encoding="utf-8")
        return path

    def files(self) -> List[Path]:
        """Return every file below the mock-ups folder, staging files included, sorted."""
        return sorted(path for path in self.mockups.rglob("*") if path.is_file()) if self.mockups.exists() else []

    def snapshot(self) -> Dict[str, Tuple[bytes, int]]:
        """Return the bytes and the modification time of every mock-up file, by name."""
        return {path.name: (path.read_bytes(), path.stat().st_mtime_ns) for path in self.files()}

    def path(self, stem: str, state: str, device: str = "desktop") -> Path:
        """Return the file of one mock-up."""
        return self.mockups / f"{stem}-{state}-{device}.html"

    def run(
        self,
        adapter: Optional[AiToolAdapter] = None,
        browser_path: Optional[str] = None,
        screen: Optional[str] = None,
        force: bool = False,
    ) -> ExitCode:
        """Run the flow once on the project and keep what it printed in ``output``."""
        probe = TtyProbe(interactive=False)
        flow = SpecMockups(
            ScopeRoots(project=self.root, home=self.home),
            self.VERSION,
            screen=screen,
            force=force,
            report_format=MockupReportFormat.TEXT,
            adapter=adapter,
            browser_path=browser_path,
            console=TerminalConsole(probe=probe),
        )
        code = flow.mockups()
        self.output = probe.output.getvalue()
        return code
