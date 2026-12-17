from __future__ import annotations

import asyncio
import io
import json
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import yaml

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.ticket.opening.opening import TicketOpening
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class SampleProject:
    """A sample project in a folder: its configuration, its roadmap, its specifications and a stand-in ticket-writer.

    Attributes:
        TICKET_ID (ClassVar[str]): The ticket every test opens.
        ITEMS (ClassVar[Dict[str, str]]): Each specification item with the path of its page below ``docs/specs``.
        PHASE_PAGE (ClassVar[str]): The phase page below ``docs/specs``.
        root (Path): The project root.
        stream (io.StringIO): What the console printed.
    """

    TICKET_ID: ClassVar[str] = "T1.01"
    PHASE_PAGE: ClassVar[str] = "00-vision/roadmap/phases/01-p1-sample.md"
    ITEMS: ClassVar[Dict[str, str]] = {
        "UC-F1-01": "02-functional/f01-sample/use-cases/uc-f1-01-sample-case.md",
        "BR-F1-01": "02-functional/f01-sample/business-rules/br-f1-01-sample-rule.md",
        "E-F1-01": "02-functional/f01-sample/data/e-f1-01-sample-entity.md",
    }
    UNKNOWN_ITEM: ClassVar[str] = "UC-F9-99"

    def __init__(self, root: Path) -> None:
        self.root = root
        self.stream = io.StringIO()

    ############################
    # Internal Helpers Methods #
    ############################

    def _page(self, item: str) -> str:
        return self.ITEMS.get(item, "02-functional/f09-none/" + item.lower() + ".md")

    def _row_cell(self, items: List[str]) -> str:
        links = [f"[{item}](../../../{self._page(item)})" for item in items]
        return "Opens a sample ticket" + (" for " + ", ".join(links) if links else "") + "."

    def _write(self, path: Path, text: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    ############################
    # Publicly Exposed Methods #
    ############################

    def specs(self) -> Path:
        """Give the specifications folder."""
        return self.root / "docs" / "specs"

    def folder(self) -> Path:
        """Give the ticket's folder."""
        return self.root / "docs" / "tickets" / self.TICKET_ID

    def link(self, item: str) -> str:
        """Give the link of an item's page, relative to the ticket's folder."""
        return "../../specs/" + self.ITEMS[item]

    def roadmap_link(self) -> str:
        """Give the link of the phase page's sprint, relative to the ticket's folder."""
        return "../../specs/" + self.PHASE_PAGE + "#s01"

    def build(self, items: Optional[List[str]] = None, specs_module: bool = True) -> Path:
        """Write the project, with a ticket row that names the given items (the three items by default)."""
        cited = list(self.ITEMS) if items is None else items
        modules = {"tickets": True, "specs": specs_module}
        data = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": modules,
        }
        self._write(self.root / "harness.yaml", yaml.safe_dump(data, sort_keys=False))
        phases = self.specs() / "00-vision" / "roadmap" / "phases"
        page = (
            "# P1: Sample\n\n"
            '## <a id="epics"></a>Epics\n\n'
            "| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| E1.1 | Sample epic | A sample | `src/sample/` | 1: T1.01 | One |\n\n"
            '### <a id="s01"></a>S01: Sample\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n"
            f"| T1.01 Sample ticket | {self._row_cell(cited)} | `src/sample/` | The sample passes. |\n"
        )
        self._write(phases / "01-p1-sample.md", page)
        graph = {"tickets": {"T1.01": {"deps": [], "sprint": "S01"}}}
        self._write(phases / "gantt" / "ticket-graph.json", json.dumps(graph))
        for item, path in self.ITEMS.items():
            self._write(self.specs() / path, f"# {item} Sample\n\nA sample page.\n")
        return self.root

    def script(
        self,
        criteria: Optional[List[str]] = None,
        sections: str = "",
        assumptions: Optional[List[str]] = None,
        marker: Optional[Path] = None,
        without: Optional[str] = None,
    ) -> str:
        """Give the script of a stand-in ticket-writer that prints a JSON answer, leaving ``without`` out."""
        answer = {
            "delivers": "A sample ticket.",
            "criteria": ["The sample works."] if criteria is None else criteria,
            "sections": sections,
            "out-of-scope": "Nothing else.",
            "assumptions": [] if assumptions is None else assumptions,
        }
        if without:
            answer.pop(without)
        lines = ["import sys", "sys.stdin.read()"]
        if marker:
            lines.append(f"open({str(marker)!r}, 'w', encoding='utf-8').write('started')")
        lines.append(f"print({json.dumps(answer)!r})")
        return "\n".join(lines) + "\n"

    def failing_adapter(self, marker: Path) -> StandInAiToolAdapter:
        """Give a stand-in adapter whose tool leaves a marker and fails."""
        script = f"open({str(marker)!r}, 'w', encoding='utf-8').write('started')\nraise SystemExit(1)\n"
        return StandInAiToolAdapter(script=script)

    def run(self, adapter: StandInAiToolAdapter, ticket_id: str = "T1.01") -> ExitCode:
        """Open the ticket and give the exit code."""
        console = TerminalConsole(ModeProbe(plain=True, stdout=self.stream))
        opening = TicketOpening(self.root, console, adapter)
        return asyncio.run(opening.open_ticket(ticket_id))

    def output(self) -> List[str]:
        """Give the lines the console printed."""
        return self.stream.getvalue().splitlines()

    def snapshot(self) -> Dict[str, Tuple[bytes, int]]:
        """Give every file of the project with its bytes and its modification time."""
        return {
            str(path.relative_to(self.root)): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }
