from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple, Union

PHASES = Path("docs/specs/00-vision/roadmap/phases")
EPICS: List[Tuple[str, str]] = [
    ("E1.1", "2: T1.01 to T1.02"),
    ("E1.2", "1: T1.03"),
    ("E1.10", "1: T1.04"),
    ("E2.1", "2: T2.01, T2.02"),
]
TICKETS = ["T1.01", "T1.02", "T1.03", "T1.04", "T2.01", "T2.02"]


def a_roadmap_of_epics(
    root: Path,
    epics: List[Tuple[str, str]] = EPICS,
    tickets: List[str] = TICKETS,
) -> None:
    """Write a roadmap whose phase pages hold the given epics, with their Tickets cell, and the given tickets."""
    phases = root / PHASES
    (phases / "gantt").mkdir(parents=True, exist_ok=True)
    for number in sorted({ticket.split(".")[0][1:] for ticket in tickets}):
        epic_rows = "".join(
            f"| {epic} | Sample epic {epic} | A sample | `src/sample/` | {cell} | One |\n"
            for epic, cell in epics
            if epic.split(".")[0] == f"E{number}"
        )
        rows = "".join(
            f"| {ticket} Sample ticket {ticket} | Delivers a sample. | `src/sample/` | It passes. |\n"
            for ticket in tickets
            if ticket.split(".")[0] == f"T{number}"
        )
        page = (
            f"# P{number}: Sample\n\n"
            '## <a id="epics"></a>Epics\n\n'
            "| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |\n"
            "| --- | --- | --- | --- | --- | --- |\n" + epic_rows + "\n"
            '### <a id="s01"></a>S01: Sample\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n" + rows
        )
        (phases / f"0{number}-p{number}-sample.md").write_text(page, encoding="utf-8")
    graph: Dict[str, Dict[str, Union[List[str], str]]] = {ticket: {"deps": [], "sprint": "S01"} for ticket in tickets}
    (phases / "gantt" / "ticket-graph.json").write_text(json.dumps({"tickets": graph}), encoding="utf-8")
