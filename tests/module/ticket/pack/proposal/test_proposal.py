from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.module.ticket.exception import SETicketRoadmapUnreadable
from hscaffold.module.ticket.pack.proposal.proposal import WorkflowPackProposal
from tests.module.ticket.opening.roadmap.helpers import RoadmapProject


class TestWorkflowPackProposal:
    SMALL = "T1.01"
    MEDIUM = "T1.02"
    LARGE = "T1.03"
    UNSIZED = "T1.04"
    UNLISTED = "T1.05"

    def a_root(self, tmp_path: Path) -> Path:
        project = RoadmapProject(tmp_path).build(graph=False)
        sizes = {self.SMALL: "S", self.MEDIUM: "M", self.LARGE: "L", self.UNSIZED: None}
        tickets: Dict[str, Dict[str, Union[str, List[str]]]] = {}
        for ticket_id, size in sizes.items():
            tickets[ticket_id] = {"deps": [], "sprint": "S01"}
            if size:
                tickets[ticket_id]["size"] = size
        project.write_graph(json.dumps({"tickets": tickets}))
        return tmp_path

    def test_a_small_ticket_is_proposed_the_quick_pack(self, tmp_path: Path) -> None:
        assert WorkflowPackProposal(self.a_root(tmp_path)).propose(self.SMALL) == "quick"

    def test_a_large_ticket_is_proposed_the_thorough_pack(self, tmp_path: Path) -> None:
        assert WorkflowPackProposal(self.a_root(tmp_path)).propose(self.LARGE) == "thorough"

    @pytest.mark.parametrize("ticket_id", [MEDIUM, UNSIZED, UNLISTED], ids=["medium", "no-size", "not-in-graph"])
    def test_any_other_ticket_is_proposed_no_pack(self, tmp_path: Path, ticket_id: str) -> None:
        assert WorkflowPackProposal(self.a_root(tmp_path)).propose(ticket_id) is None

    def test_the_mapping_of_sizes_to_packs_is_in_the_packaged_configuration(self) -> None:
        assert AppConfigFile().section(WorkflowPackProposal.SECTION) == {"S": "quick", "L": "thorough"}
        assert WorkflowPackProposal.SECTION == "workflow-proposal"

    def test_a_missing_ticket_graph_is_refused(self, tmp_path: Path) -> None:
        RoadmapProject(tmp_path).build(graph=False)

        with pytest.raises(SETicketRoadmapUnreadable):
            WorkflowPackProposal(tmp_path).propose(self.SMALL)
