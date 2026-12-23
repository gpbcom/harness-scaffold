from __future__ import annotations

# Standard library imports
import io
import json
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.pack.file.file import WorkflowPackFile
from hscaffold.module.ticket.pack.proposal.proposal import WorkflowPackProposal
from hscaffold.module.ticket.pack.selection.selection import TicketPackSelection
from tests.engine.orchestrator.pack.file.helpers import (
    ENGINE_VERSION,
    smallest_pack,
    smallest_pack_without_step,
    smallest_steps,
    write_pack,
)
from tests.module.ticket.assignee.helpers import printed

SMALL = "T1.01"
MEDIUM = "T1.02"
LARGE = "T1.03"
SIZES = {SMALL: "S", MEDIUM: "M", LARGE: "L"}
PACKS = ("default", "quick", "thorough")
FAULTS = ("missing", "invalid", "unknown-step-kind", "engine-excluded")


def write_roadmap(root: Path) -> None:
    folder = root / "docs" / "specs" / "00-vision" / "roadmap" / "phases" / "gantt"
    folder.mkdir(parents=True, exist_ok=True)
    tickets = {ticket: {"deps": [], "sprint": "S01", "size": size} for ticket, size in SIZES.items()}
    (folder / "ticket-graph.json").write_text(json.dumps({"tickets": tickets}), encoding="utf-8")


def packs_folder(root: Path) -> Path:
    return root / "packs"


def write_project(root: Path) -> Path:
    write_roadmap(root)
    packs_folder(root).mkdir(parents=True, exist_ok=True)
    for name in PACKS:
        write_pack(packs_folder(root), smallest_pack(name), name)
    return root


def break_pack(root: Path, name: str, fault: str) -> None:
    path = packs_folder(root) / f"{name}.yaml"
    path.unlink(missing_ok=True)
    steps: List[JsonValue] = [{"name": "ship", "kind": "deploy"}, *smallest_steps()]
    broken: Dict[str, Optional[Dict[str, JsonValue]]] = {
        "missing": None,
        "invalid": {**smallest_pack_without_step("code-review"), "name": name},
        "unknown-step-kind": {**smallest_pack(name), "steps": steps},
        "engine-excluded": smallest_pack(name, engine=">=99"),
    }
    data = broken[fault]
    if data is not None:
        write_pack(packs_folder(root), data, name)


def a_selection(root: Path, console: TerminalConsole) -> TicketPackSelection:
    return TicketPackSelection(
        root,
        console=console,
        packs=WorkflowPackFile(folder=packs_folder(root), version=ENGINE_VERSION),
        proposal=WorkflowPackProposal(root),
    )


def warnings(console: TerminalConsole) -> List[str]:
    return [line for line in printed(console).splitlines() if "warning" in line]


def typed_characters_read(console: TerminalConsole) -> int:
    stream = console.probe.in_stream()
    assert isinstance(stream, io.StringIO)
    return stream.tell()
