from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from tests.module.ticket.opening.roadmap.helpers import RoadmapProject


class TestRoadmapRows:
    PHASES = RoadmapProject.PHASES
    GRAPH = {
        "T2.09": [],
        "T2.10": ["T2.09"],
        "T9.01": ["T2.10"],
        "T10.01": ["T9.01", "T2.09"],
    }

    def _page(self, number: int, ids: List[str], epic_range: str) -> str:
        lines = [
            f"# P{number}: Phase {number}",
            "",
            "| ID | Epic | Delivers | Where | Tickets | Parallel |",
            "| --- | --- | --- | --- | --- | --- |",
            f"| E{number}.1 | Epic {number} | Things | `src/` | 2: {epic_range} | Many |",
            "",
            '### <a id="s01"></a>S01: the sprint',
            "",
            "| Ticket | Delivers | Where | Done when |",
            "| --- | --- | --- | --- |",
        ]
        lines += [f"| {tid} Title of {tid} | Delivers {tid} | `src/x/` | {tid} done |" for tid in ids]
        return "\n".join(lines) + "\n"

    def _graph(self) -> Dict[str, Dict[str, Union[str, List[str]]]]:
        return {tid: {"deps": deps, "sprint": "S01"} for tid, deps in self.GRAPH.items()}

    def _project(self, tmp_path: Path, graph: bool = True) -> Roadmap:
        phases = tmp_path / self.PHASES
        (phases / "gantt").mkdir(parents=True)
        (phases / "a-p10.md").write_text(self._page(10, ["T10.01"], "T10.01"), encoding="utf-8")
        (phases / "b-p9.md").write_text(self._page(9, ["T9.01"], "T9.01"), encoding="utf-8")
        (phases / "c-p2.md").write_text(self._page(2, ["T2.10", "T2.09"], "T2.09 to T2.10"), encoding="utf-8")
        if graph:
            (phases / "gantt" / "ticket-graph.json").write_text(
                json.dumps({"tickets": self._graph()}), encoding="utf-8"
            )
        return Roadmap(tmp_path)

    def test_every_row_of_the_pages_is_returned_sorted_by_phase_then_number(self, tmp_path: Path) -> None:
        rows = self._project(tmp_path).rows()

        assert [row.id for row in rows] == ["T2.09", "T2.10", "T9.01", "T10.01"]
        assert all(isinstance(row, RoadmapTicketRow) for row in rows)

    def test_a_row_holds_its_epic_and_its_prerequisites(self, tmp_path: Path) -> None:
        rows = {row.id: row for row in self._project(tmp_path).rows()}

        assert rows["T2.10"].epic == "E2.1 Epic 2"
        assert rows["T2.10"].prerequisites == ["T2.09"]
        assert rows["T10.01"].epic == "E10.1 Epic 10"
        assert rows["T10.01"].prerequisites == ["T9.01", "T2.09"]
        assert rows["T9.01"].phase_title == "P9: Phase 9"
        assert rows["T9.01"].sprint == "S01"

    def test_the_rows_equal_the_find_of_each_id(self, tmp_path: Path) -> None:
        roadmap = self._project(tmp_path)

        assert roadmap.rows() == [roadmap.find(tid) for tid in ["T2.09", "T2.10", "T9.01", "T10.01"]]

    def test_a_missing_graph_is_unreadable(self, tmp_path: Path) -> None:
        roadmap = self._project(tmp_path, graph=False)

        with pytest.raises(SETicketRoadmapUnreadable):
            roadmap.rows()

    def test_a_graph_with_no_entry_for_a_row_is_unreadable(self, tmp_path: Path) -> None:
        roadmap = self._project(tmp_path)
        graph = self._graph()
        del graph["T9.01"]
        (tmp_path / self.PHASES / "gantt" / "ticket-graph.json").write_text(
            json.dumps({"tickets": graph}), encoding="utf-8"
        )

        with pytest.raises(SETicketRoadmapUnreadable):
            roadmap.rows()

    def test_a_missing_phases_folder_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketRoadmapUnreadable):
            Roadmap(tmp_path).rows()

    def test_two_calls_give_equal_answers(self, tmp_path: Path) -> None:
        roadmap = self._project(tmp_path)

        assert roadmap.rows() == roadmap.rows()
