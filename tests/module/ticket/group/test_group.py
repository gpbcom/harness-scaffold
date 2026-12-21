from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.ticket.group.exception import SETicketGroupEmpty, SETicketGroupReferenceUnknown
from hscaffold.module.ticket.group.group import TicketGroup
from tests.module.ticket.group.helpers import (
    approve_push,
    ids,
    init_repository,
    merge_ticket,
    write_plan,
    write_roadmap,
)


class TestTicketGroup:
    TICKETS: ClassVar[Dict[str, List[str]]] = {
        "T1.01": [],
        "T1.02": ["T1.01"],
        "T1.03": [],
        "T2.01": ["T1.02"],
        "T2.02": [],
        "T3.01": [],
    }
    EPICS: ClassVar[Dict[str, List[str]]] = {
        "E1.1": ["T1.01", "T1.02"],
        "E1.10": ["T1.03"],
        "E2.1": ["T2.01", "T2.02"],
    }

    def _group(self, root: Path, tickets: Optional[Dict[str, List[str]]] = None) -> TicketGroup:
        write_roadmap(root, tickets if tickets is not None else self.TICKETS, self.EPICS)
        init_repository(root)
        return TicketGroup(root)

    def test_a_ticket_reference_names_that_ticket(self, tmp_path: Path) -> None:
        assert ids(self._group(tmp_path).members(["T2.01"])) == ["T2.01"]

    def test_an_epic_reference_names_the_tickets_of_that_epic_only(self, tmp_path: Path) -> None:
        assert ids(self._group(tmp_path).members(["E1.1"])) == ["T1.01", "T1.02"]

    def test_an_epic_reference_is_not_a_prefix_of_another_epic(self, tmp_path: Path) -> None:
        assert ids(self._group(tmp_path).members(["E1.10"])) == ["T1.03"]

    def test_a_phase_reference_names_every_ticket_of_the_phase(self, tmp_path: Path) -> None:
        assert ids(self._group(tmp_path).members(["P2"])) == ["T2.01", "T2.02"]

    def test_a_phase_reference_is_not_a_prefix_of_another_phase(self, tmp_path: Path) -> None:
        write_roadmap(tmp_path, {"T1.01": [], "T10.01": []})
        init_repository(tmp_path)

        assert ids(TicketGroup(tmp_path).members(["P1"])) == ["T1.01"]

    def test_several_references_keep_each_ticket_once(self, tmp_path: Path) -> None:
        members = self._group(tmp_path).members(["P1", "E1.1", "T1.02", "T3.01", "T3.01"])

        assert ids(members) == ["T1.01", "T1.02", "T1.03", "T3.01"]

    def test_the_references_order_does_not_change_the_group_order(self, tmp_path: Path) -> None:
        members = self._group(tmp_path).members(["T3.01", "T2.02", "T1.03"])

        assert ids(members) == ["T1.03", "T2.02", "T3.01"]

    def test_a_prerequisite_in_the_group_comes_before_the_ticket_that_needs_it(self, tmp_path: Path) -> None:
        tickets = {"T1.01": ["T1.03"], "T1.02": [], "T1.03": []}

        members = self._group(tmp_path, tickets).members(["P1"])

        assert ids(members) == ["T1.02", "T1.03", "T1.01"]

    def test_a_prerequisite_outside_the_group_changes_nothing(self, tmp_path: Path) -> None:
        members = self._group(tmp_path).members(["T2.01", "T2.02"])

        assert ids(members) == ["T2.01", "T2.02"]

    def test_members_keep_the_done_tickets(self, tmp_path: Path) -> None:
        group = self._group(tmp_path)
        merge_ticket(tmp_path, "T1.01")

        assert ids(group.members(["E1.1"])) == ["T1.01", "T1.02"]
        assert group.left_out == []

    def test_resolve_leaves_out_a_merged_ticket(self, tmp_path: Path) -> None:
        group = self._group(tmp_path)
        merge_ticket(tmp_path, "T1.01")

        rows = asyncio.run(group.resolve(["E1.1"]))

        assert ids(rows) == ["T1.02"]
        assert group.left_out == ["T1.01"]

    def test_resolve_leaves_out_a_finished_ticket(self, tmp_path: Path) -> None:
        group = self._group(tmp_path)
        approve_push(write_plan(tmp_path, "T1.02", ["src/a.py"]))

        rows = asyncio.run(group.resolve(["P1"]))

        assert ids(rows) == ["T1.01", "T1.03"]
        assert group.left_out == ["T1.02"]

    def test_resolve_lists_the_left_out_tickets_in_group_order(self, tmp_path: Path) -> None:
        group = self._group(tmp_path)
        merge_ticket(tmp_path, "T2.01")
        merge_ticket(tmp_path, "T1.03")

        rows = asyncio.run(group.resolve(["P1", "P2"]))

        assert ids(rows) == ["T1.01", "T1.02", "T2.02"]
        assert group.left_out == ["T1.03", "T2.01"]

    def test_resolve_with_nothing_done_leaves_nothing_out(self, tmp_path: Path) -> None:
        group = self._group(tmp_path)

        rows = asyncio.run(group.resolve(["P2"]))

        assert ids(rows) == ["T2.01", "T2.02"]
        assert group.left_out == []

    def test_a_plan_that_is_not_approved_for_push_does_not_finish_a_ticket(self, tmp_path: Path) -> None:
        group = self._group(tmp_path)
        write_plan(tmp_path, "T1.01", ["src/a.py"])

        assert ids(asyncio.run(group.resolve(["T1.01"]))) == ["T1.01"]

    @pytest.mark.parametrize("reference", ["T9.99", "E9.9", "P9"])
    def test_a_reference_that_names_no_ticket_is_refused(self, tmp_path: Path, reference: str) -> None:
        with pytest.raises(SETicketGroupReferenceUnknown) as raised:
            self._group(tmp_path).members([reference])

        assert reference in raised.value.cause

    @pytest.mark.parametrize("reference", ["banana", "T1.1", "t1.01", "E1", "P", "T1.01 T1.02"])
    def test_a_malformed_reference_is_refused(self, tmp_path: Path, reference: str) -> None:
        with pytest.raises(SETicketGroupReferenceUnknown) as raised:
            self._group(tmp_path).members([reference])

        assert reference in raised.value.cause

    def test_the_cause_names_every_unknown_reference(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketGroupReferenceUnknown) as raised:
            self._group(tmp_path).members(["T1.01", "T9.99", "banana", "P9"])

        for reference in ["T9.99", "banana", "P9"]:
            assert reference in raised.value.cause
        assert "T1.01" not in raised.value.cause

    def test_resolve_refuses_an_unknown_reference(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketGroupReferenceUnknown):
            asyncio.run(self._group(tmp_path).resolve(["T9.99"]))

    @pytest.mark.parametrize("references", [[], [""], ["  ", "\n"]])
    def test_no_reference_is_refused(self, tmp_path: Path, references: List[str]) -> None:
        with pytest.raises(SETicketGroupEmpty):
            self._group(tmp_path).members(references)

    def test_resolve_refuses_no_reference(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketGroupEmpty):
            asyncio.run(self._group(tmp_path).resolve([]))

    def test_the_errors_carry_their_exit_codes(self) -> None:
        assert SETicketGroupEmpty.EXIT_CODE == ExitCode.USAGE
        assert SETicketGroupReferenceUnknown.EXIT_CODE == ExitCode.USAGE
        assert SETicketGroupEmpty("cause", "action").action == "action"

    @pytest.mark.parametrize(
        ("references", "expected"),
        [
            (["T1.01"], True),
            (["T12.34"], True),
            (["E1.1"], False),
            (["P1"], False),
            (["banana"], False),
            (["T1.01", "T1.02"], False),
            ([], False),
        ],
    )
    def test_only_one_ticket_id_is_single(self, tmp_path: Path, references: List[str], expected: bool) -> None:
        assert TicketGroup(tmp_path).is_single(references) is expected
