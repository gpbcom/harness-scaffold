from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Union


class RoadmapProject:
    """A small roadmap in ``tmp_path`` shaped like this repository's P5 page and ticket graph.

    The page holds an H1, an epic table, a sprint overview table that also names ``T1.09``, a ``S01`` heading and its
    four-column ticket table. ``T1.04`` has a row and a graph entry but no epic.
    """

    PHASES = "docs/specs/00-vision/roadmap/phases"
    PAGE = "01-p1-demo.md"
    PAGE_PATH = f"{PHASES}/{PAGE}"
    TITLE = "P1: Demo phase"
    IDS = ["T1.01", "T1.02", "T1.03", "T1.04", "T1.05"]

    def __init__(self, root: Path, newline: str = "\n") -> None:
        self.root = root
        self.newline = newline

    def lines(self) -> List[str]:
        return [
            f"# {self.TITLE}",
            "",
            "## Epics",
            "",
            "| ID | Epic | Delivers | Where | Tickets | Parallel |",
            "| --- | --- | --- | --- | --- | --- |",
            "| E1.1 | Orchestrator | The engine | `src/` | 13: T1.01 to T1.03, T1.05 | Many |",
            "",
            "## Sprint plan",
            "",
            "| Sprint | Tickets | Goal | Demo |",
            "| --- | --- | --- | --- |",
            "| [S01](#s01) | T1.01 First · T1.09 Only overview | A goal | A demo |",
            "",
            '### <a id="s01"></a>S01: the first sprint',
            "",
            "| Ticket | Delivers | Where | Done when |",
            "| --- | --- | --- | --- |",
            "| T1.01 First ticket | Opens with [UC-F5-01](../x.md) and [BR-F5-06](../../y.md#z) "
            "| `src/a/`, [T1](../t.md) | A check passes |",
            "| T1.02 Second ticket | Escaped a \\| b | `src/b/` | Done \\| really |",
            "| T1.03 Third ticket | Third | `src/c/` | Third done |",
            "| T1.04 Fourth ticket | Fourth | `src/d/` | Fourth done |",
            "| T1.05 Fifth ticket | Fifth | `src/e/` | Fifth done |",
            "",
        ]

    def graph(self) -> Dict[str, Dict[str, Union[str, List[str]]]]:
        deps = {"T1.01": [], "T1.02": ["T1.01"], "T1.03": ["T1.01", "T1.02"], "T1.04": [], "T1.05": ["T1.03"]}
        return {tid: {"deps": value, "sprint": "S01"} for tid, value in deps.items()}

    def build(self, graph: bool = True) -> RoadmapProject:
        phases = self.root / self.PHASES
        (phases / "gantt").mkdir(parents=True, exist_ok=True)
        text = self.newline.join(self.lines())
        (phases / self.PAGE).write_bytes(text.encode("utf-8"))
        if graph:
            self.write_graph(json.dumps({"tickets": self.graph()}))
        return self

    def write_graph(self, text: str) -> None:
        (self.root / self.PHASES / "gantt" / "ticket-graph.json").write_text(text, encoding="utf-8")

    def drop_graph(self) -> None:
        (self.root / self.PHASES / "gantt" / "ticket-graph.json").unlink()
