from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Dict, List

import pytest

from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.board.file.file import BoardFile
from hscaffold.module.ticket.group.exception import SETicketGroupReferenceUnknown
from hscaffold.module.ticket.group.group import TicketGroup
from tests.module.ticket.group.planning.helpers import init_repository


class TestTicketGroupIssue:
    TICKETS: ClassVar[Dict[str, List[str]]] = {"T1.01": [], "T1.02": [], "T2.01": []}

    def _record(self, roadmap_id: str, kind: BoardItemKind, tool_id: str) -> BoardRecord:
        return BoardRecord(roadmap_id=roadmap_id, kind=kind, title=f"Item {roadmap_id}", tool_id=tool_id)

    def _group(self, root: Path, *records: BoardRecord) -> TicketGroup:
        init_repository(root, self.TICKETS)
        if records:
            BoardFile(root).write(BoardRegister(items=list(records)))
        return TicketGroup(root)

    def _ticket_group(self, root: Path) -> TicketGroup:
        return self._group(root, self._record("T1.01", BoardItemKind.TICKET, "12"))

    @pytest.mark.parametrize(("reference", "tool_id"), [("#12", "12"), ("DEMO-7", "DEMO-7")])
    def test_an_issue_reference_names_the_ticket_of_its_record(
        self, tmp_path: Path, reference: str, tool_id: str
    ) -> None:
        group = self._group(tmp_path, self._record("T1.01", BoardItemKind.TICKET, tool_id))

        assert [row.id for row in group.members([reference])] == ["T1.01"]

    @pytest.mark.parametrize(
        ("roadmap_id", "kind", "expected"),
        [("E1.1", BoardItemKind.EPIC, ["T1.01", "T1.02"]), ("P2", BoardItemKind.PHASE, ["T2.01"])],
    )
    def test_the_issue_of_an_epic_or_a_phase_names_its_tickets(
        self, tmp_path: Path, roadmap_id: str, kind: BoardItemKind, expected: List[str]
    ) -> None:
        group = self._group(tmp_path, self._record(roadmap_id, kind, "3"))

        assert [row.id for row in group.members(["#3"])] == expected

    def test_an_issue_reference_gives_the_roadmap_id_of_its_record(self, tmp_path: Path) -> None:
        assert self._ticket_group(tmp_path).issue("#12") == "T1.01"

    def test_an_issue_reference_that_no_record_holds_gives_nothing(self, tmp_path: Path) -> None:
        assert self._ticket_group(tmp_path).issue("#99") is None

    def test_an_unreadable_board_file_gives_no_roadmap_id(self, tmp_path: Path) -> None:
        group = self._ticket_group(tmp_path)
        BoardFile(tmp_path).path().write_text("not json", encoding="utf-8")

        assert group.issue("#12") is None

    def test_an_issue_reference_that_no_record_holds_is_refused_by_name(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketGroupReferenceUnknown, match="#99"):
            self._ticket_group(tmp_path).members(["#99"])

    def test_an_issue_reference_without_a_board_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketGroupReferenceUnknown, match="#12"):
            self._group(tmp_path).members(["#12"])

    def test_an_issue_reference_is_not_a_single_ticket(self, tmp_path: Path) -> None:
        assert self._ticket_group(tmp_path).is_single(["#12"]) is False

    @pytest.mark.parametrize("references", [["#12", "T1.02"], ["#12", "T1.02", "T1.01"]])
    def test_mixed_references_name_each_ticket_once(self, tmp_path: Path, references: List[str]) -> None:
        members = self._ticket_group(tmp_path).members(references)

        assert [row.id for row in members] == ["T1.01", "T1.02"]
