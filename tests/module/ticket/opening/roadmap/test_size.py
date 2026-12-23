from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from tests.module.ticket.opening.roadmap.helpers import RoadmapProject


class TestRoadmapSize:
    TICKET = "T1.05"

    def _roadmap(self, tmp_path: Path, extra: Dict[str, Union[str, int, bool, List[str], None]]) -> Roadmap:
        project = RoadmapProject(tmp_path).build()
        tickets: Dict[str, Dict[str, Union[str, int, bool, List[str], None]]] = {
            ticket_id: {**entry} for ticket_id, entry in project.graph().items()
        }
        tickets[self.TICKET].update(extra)
        project.write_graph(json.dumps({"tickets": tickets}))
        return Roadmap(project.root)

    @pytest.mark.parametrize(("size", "expected"), [("S", "S"), (" L ", "L")])
    def test_the_size_of_a_ticket_is_that_of_its_graph_entry_stripped(
        self, tmp_path: Path, size: str, expected: str
    ) -> None:
        assert self._roadmap(tmp_path, {"size": size}).size(self.TICKET) == expected

    @pytest.mark.parametrize(
        "extra",
        [{}, {"size": ""}, {"size": "   "}, {"size": None}, {"size": 3}, {"size": True}, {"size": ["S"]}],
        ids=["missing", "empty", "blank", "null", "number", "boolean", "list"],
    )
    def test_an_entry_without_a_usable_size_gives_none(
        self, tmp_path: Path, extra: Dict[str, Union[str, int, bool, List[str], None]]
    ) -> None:
        assert self._roadmap(tmp_path, extra).size(self.TICKET) is None

    def test_a_ticket_the_graph_does_not_hold_gives_none(self, tmp_path: Path) -> None:
        assert self._roadmap(tmp_path, {"size": "S"}).size("T9.99") is None

    def test_a_missing_graph_is_unreadable(self, tmp_path: Path) -> None:
        project = RoadmapProject(tmp_path).build(graph=False)

        with pytest.raises(SETicketRoadmapUnreadable):
            Roadmap(project.root).size(self.TICKET)

    def test_a_graph_that_is_not_json_is_unreadable(self, tmp_path: Path) -> None:
        project = RoadmapProject(tmp_path).build()
        project.write_graph("{not json")

        with pytest.raises(SETicketRoadmapUnreadable):
            Roadmap(project.root).size(self.TICKET)

    def test_a_size_in_the_entry_leaves_the_prerequisites_of_the_ticket_unchanged(self, tmp_path: Path) -> None:
        roadmap = self._roadmap(tmp_path, {"size": "M"})

        assert roadmap.size(self.TICKET) == "M"
        assert roadmap.find(self.TICKET).prerequisites == ["T1.03"]
