from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable, SETicketUnknown
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from tests.module.ticket.opening.roadmap.helpers import RoadmapProject


class TestRoadmap:
    def _roadmap(self, tmp_path: Path, newline: str = "\n") -> Roadmap:
        return Roadmap(RoadmapProject(tmp_path, newline).build().root)

    def test_the_constants_name_the_phases_folder_and_the_graph(self) -> None:
        assert Roadmap.PHASES_FOLDER == "docs/specs/00-vision/roadmap/phases"
        assert Roadmap.GRAPH_FILE == "gantt/ticket-graph.json"
        assert Roadmap.NEAREST_MAX == 3

    def test_the_ids_are_the_tickets_with_a_row_sorted(self, tmp_path: Path) -> None:
        assert self._roadmap(tmp_path).ids() == ["T1.01", "T1.02", "T1.03", "T1.04", "T1.05"]

    def test_a_ticket_named_only_in_the_sprint_overview_is_not_a_row(self, tmp_path: Path) -> None:
        roadmap = self._roadmap(tmp_path)

        assert "T1.09" not in roadmap.ids()
        with pytest.raises(SETicketUnknown):
            roadmap.find("T1.09")

    def test_the_row_of_a_ticket_holds_every_field(self, tmp_path: Path) -> None:
        row = self._roadmap(tmp_path).find("T1.03")

        assert row.id == "T1.03"
        assert row.title == "Third ticket"
        assert row.phase_title == RoadmapProject.TITLE
        assert row.phase_page == RoadmapProject.PAGE_PATH
        assert row.sprint == "S01"
        assert row.epic == "E1.1 Orchestrator"
        assert row.delivers == "Third"
        assert row.where == "`src/c/`"
        assert row.done_when == "Third done"
        assert row.prerequisites == ["T1.01", "T1.02"]

    def test_links_are_replaced_by_their_labels(self, tmp_path: Path) -> None:
        row = self._roadmap(tmp_path).find("T1.01")

        assert row.delivers == "Opens with UC-F5-01 and BR-F5-06"
        assert row.where == "`src/a/`, T1"
        assert "](" not in row.delivers

    def test_an_escaped_pipe_stays_in_its_cell(self, tmp_path: Path) -> None:
        row = self._roadmap(tmp_path).find("T1.02")

        assert row.delivers == "Escaped a | b"
        assert row.done_when == "Done | really"

    def test_the_prerequisites_come_from_the_graph(self, tmp_path: Path) -> None:
        roadmap = self._roadmap(tmp_path)

        assert roadmap.find("T1.01").prerequisites == []
        assert roadmap.find("T1.05").prerequisites == ["T1.03"]

    @pytest.mark.parametrize("ticket_id", ["T1.01", "T1.02", "T1.03", "T1.05"])
    def test_the_epic_is_found_through_a_range_and_through_a_single_id(self, tmp_path: Path, ticket_id: str) -> None:
        assert self._roadmap(tmp_path).find(ticket_id).epic == "E1.1 Orchestrator"

    def test_the_epic_is_none_when_no_epic_holds_the_ticket(self, tmp_path: Path) -> None:
        assert self._roadmap(tmp_path).find("T1.04").epic is None

    def test_an_unknown_ticket_has_its_cause_and_the_nearest_ids(self, tmp_path: Path) -> None:
        roadmap = self._roadmap(tmp_path)

        with pytest.raises(SETicketUnknown) as caught:
            roadmap.find("T1.05x")

        assert caught.value.cause == "Unknown ticket T1.05x."
        assert "T1.05" in caught.value.action
        held = [value for value in roadmap.ids() if value in caught.value.action]
        assert 1 <= len(held) <= Roadmap.NEAREST_MAX

    def test_a_missing_phases_folder_is_unreadable(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketRoadmapUnreadable):
            Roadmap(tmp_path).find("T1.01")

    def test_a_missing_graph_is_unreadable(self, tmp_path: Path) -> None:
        project = RoadmapProject(tmp_path).build()
        project.drop_graph()

        with pytest.raises(SETicketRoadmapUnreadable):
            Roadmap(project.root).find("T1.01")

    @pytest.mark.parametrize("text", ["{not json", "[]", '{"tickets": []}', '{"other": {}}'])
    def test_a_malformed_graph_is_unreadable(self, tmp_path: Path, text: str) -> None:
        project = RoadmapProject(tmp_path).build()
        project.write_graph(text)

        with pytest.raises(SETicketRoadmapUnreadable):
            Roadmap(project.root).find("T1.01")

    def test_a_ticket_the_graph_does_not_hold_is_unreadable(self, tmp_path: Path) -> None:
        project = RoadmapProject(tmp_path).build()
        project.write_graph('{"tickets": {"T1.02": {"deps": [], "sprint": "S01"}}}')

        with pytest.raises(SETicketRoadmapUnreadable):
            Roadmap(project.root).find("T1.01")

    def test_crlf_line_ends_give_the_same_rows(self, tmp_path: Path) -> None:
        lf = self._roadmap(tmp_path / "lf")
        crlf = self._roadmap(tmp_path / "crlf", "\r\n")

        assert crlf.ids() == lf.ids()
        assert crlf.find("T1.01") == lf.find("T1.01")
        assert crlf.find("T1.02") == lf.find("T1.02")
