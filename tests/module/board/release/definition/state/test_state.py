from __future__ import annotations

# Standard library imports
from typing import List, Sequence, Set

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseDefinitionState, ReleaseStepKind
from hscaffold.model.module.board.release.definition.status.status import ReleaseStatus
from hscaffold.module.board.release.definition.state.state import ReleaseStateReader
from hscaffold.module.board.release.definition.step.step import ReleaseSteps


class TestReleaseStateReader:
    def _steps(self) -> ReleaseSteps:
        items = [
            ("P1", BoardItemKind.PHASE, None),
            ("P2", BoardItemKind.PHASE, None),
            ("P10", BoardItemKind.PHASE, None),
            ("E1.1", BoardItemKind.EPIC, "P1"),
            ("E1.2", BoardItemKind.EPIC, "P1"),
            ("E2.1", BoardItemKind.EPIC, "P2"),
            ("E2.2", BoardItemKind.EPIC, "P2"),
            ("E10.1", BoardItemKind.EPIC, "P10"),
            ("T10.01", BoardItemKind.TICKET, "E10.1"),
            ("T2.01", BoardItemKind.TICKET, "E2.1"),
            ("T1.03", BoardItemKind.TICKET, "E1.2"),
            ("T1.02", BoardItemKind.TICKET, "E1.1"),
            ("T1.01", BoardItemKind.TICKET, "E1.1"),
        ]
        return ReleaseSteps(
            [
                BoardRecord(roadmap_id=roadmap_id, kind=kind, title=f"Item {roadmap_id}", parent=parent)
                for roadmap_id, kind, parent in items
            ]
        )

    def _definition(self, step_kind: ReleaseStepKind, step: Sequence[str], version: str = "1.0.0") -> ReleaseDefinition:
        return ReleaseDefinition(
            version=version, name=f"Release {version}", step_kind=step_kind, step=list(step), line=5
        )

    def _status(
        self,
        definition: ReleaseDefinition,
        merged: Set[str],
        closed: Set[str],
        tags: Sequence[str] = (),
    ) -> ReleaseStatus:
        reader = ReleaseStateReader(self._steps(), tags, merged, closed)
        statuses = reader.states([definition])
        assert len(statuses) == 1
        return statuses[0]

    @pytest.mark.parametrize(
        ("step_kind", "step", "tickets"),
        [
            (ReleaseStepKind.PHASE, ["P1"], ["T1.01", "T1.02", "T1.03"]),
            (ReleaseStepKind.EPIC, ["E1.1"], ["T1.01", "T1.02"]),
            (ReleaseStepKind.TICKETS, ["T2.01", "T1.03"], ["T1.03", "T2.01"]),
        ],
    )
    def test_a_release_whose_step_is_all_merged_and_not_tagged_is_reached(
        self, step_kind: ReleaseStepKind, step: List[str], tickets: List[str]
    ) -> None:
        definition = self._definition(step_kind, step)

        status = self._status(definition, merged=set(tickets), closed=set())

        assert status.definition == definition
        assert status.state is ReleaseDefinitionState.REACHED
        assert status.left == []

    @pytest.mark.parametrize(
        ("step_kind", "step", "merged", "left"),
        [
            (ReleaseStepKind.PHASE, ["P1"], {"T1.01", "T1.03"}, ["T1.02"]),
            (ReleaseStepKind.EPIC, ["E1.1"], {"T1.01", "T1.03"}, ["T1.02"]),
            (ReleaseStepKind.TICKETS, ["T1.03", "T2.01"], {"T1.03", "T1.01"}, ["T2.01"]),
        ],
    )
    def test_a_finished_ticket_that_is_not_merged_leaves_the_release_pending(
        self, step_kind: ReleaseStepKind, step: List[str], merged: Set[str], left: List[str]
    ) -> None:
        status = self._status(self._definition(step_kind, step), merged=merged, closed=set())

        assert status.state is ReleaseDefinitionState.PENDING
        assert status.left == left

    @pytest.mark.parametrize(
        ("merged", "closed"),
        [
            ({"T1.01", "T1.03"}, {"T1.02"}),
            (set(), {"T1.01", "T1.02", "T1.03"}),
        ],
    )
    def test_a_ticket_closed_without_anything_merged_does_not_hold_the_step(
        self, merged: Set[str], closed: Set[str]
    ) -> None:
        status = self._status(self._definition(ReleaseStepKind.PHASE, ["P1"]), merged=merged, closed=closed)

        assert status.state is ReleaseDefinitionState.REACHED
        assert status.left == []

    @pytest.mark.parametrize(
        ("step_kind", "step", "merged"),
        [
            (ReleaseStepKind.PHASE, ["P1"], {"T1.01"}),
            (ReleaseStepKind.EPIC, ["E2.1"], set()),
            (ReleaseStepKind.TICKETS, ["T1.01", "T2.01"], set()),
            (ReleaseStepKind.EPIC, ["E2.2"], set()),
        ],
    )
    def test_a_release_whose_tag_exists_is_released_whatever_its_tickets(
        self, step_kind: ReleaseStepKind, step: List[str], merged: Set[str]
    ) -> None:
        definition = self._definition(step_kind, step)

        status = self._status(definition, merged=merged, closed=set(), tags=["v0.9.0", "v1.0.0"])

        assert status.definition == definition
        assert status.state is ReleaseDefinitionState.RELEASED
        assert status.left == []

    @pytest.mark.parametrize("tag", ["v1.0.1", "v0.1.0", "1.0.0"])
    def test_another_tag_does_not_release_the_version(self, tag: str) -> None:
        definition = self._definition(ReleaseStepKind.EPIC, ["E1.1"])

        status = self._status(definition, merged=set(), closed=set(), tags=[tag])

        assert status.state is ReleaseDefinitionState.PENDING
        assert status.left == ["T1.01", "T1.02"]

    @pytest.mark.parametrize(
        ("step_kind", "step", "left"),
        [
            (ReleaseStepKind.PHASE, ["P1"], ["T1.01", "T1.02", "T1.03"]),
            (ReleaseStepKind.TICKETS, ["T10.01", "T2.01", "T1.02"], ["T1.02", "T2.01", "T10.01"]),
        ],
    )
    def test_the_tickets_left_are_sorted_by_phase_then_ticket_number(
        self, step_kind: ReleaseStepKind, step: List[str], left: List[str]
    ) -> None:
        status = self._status(self._definition(step_kind, step), merged=set(), closed=set())

        assert status.left == left

    def test_a_step_that_holds_no_ticket_is_pending_with_nothing_left(self) -> None:
        definition = self._definition(ReleaseStepKind.EPIC, ["E2.2"])

        status = self._status(definition, merged={"T1.01"}, closed={"T1.02"})

        assert status.state is ReleaseDefinitionState.PENDING
        assert status.left == []

    def test_the_statuses_follow_the_order_of_the_definitions(self) -> None:
        pending = self._definition(ReleaseStepKind.EPIC, ["E2.1"], version="1.2.0")
        released = self._definition(ReleaseStepKind.PHASE, ["P10"], version="1.0.0")
        reached = self._definition(ReleaseStepKind.EPIC, ["E1.1"], version="1.1.0")
        reader = ReleaseStateReader(self._steps(), ["v1.0.0"], {"T1.01", "T1.02"}, set())

        statuses = reader.states([pending, released, reached])

        assert [status.definition for status in statuses] == [pending, released, reached]
        assert [status.state for status in statuses] == [
            ReleaseDefinitionState.PENDING,
            ReleaseDefinitionState.RELEASED,
            ReleaseDefinitionState.REACHED,
        ]
        assert [status.left for status in statuses] == [["T2.01"], [], []]

    def test_no_definition_gives_no_status(self) -> None:
        reader = ReleaseStateReader(self._steps(), [], set(), set())

        assert reader.states([]) == []
