from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Set

import pytest

from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.group.pilot.pilot import TicketPilots
from tests.module.ticket.start.rule.rule.helpers import a_row


class TestTicketPilots:
    def _row(self, ticket: str, where: str, prerequisites: Optional[List[str]] = None) -> RoadmapTicketRow:
        return a_row(ticket, prerequisites).model_copy(update={"where": where})

    @pytest.mark.parametrize(
        ("area", "expected"),
        [
            ("frontend/app/", "frontend"),
            ("frontend/backoffice/", "frontend"),
            ("infra/", "infra"),
            ("docs/", ""),
            ("docs/specs/", ""),
            ("mkdocs.yml", ""),
            ("src/a.py", ""),
        ],
    )
    def test_the_kind_of_an_area_is_the_first_folder_of_a_folder_area(
        self, tmp_path: Path, area: str, expected: str
    ) -> None:
        assert TicketPilots(tmp_path).kind(area) == expected

    def test_the_kinds_of_a_row_leave_out_the_areas_with_no_kind(self, tmp_path: Path) -> None:
        row = self._row("T2.01", "`frontend/app/`, `infra/helm/`, `docs/`, `mkdocs.yml`")

        assert TicketPilots(tmp_path).kinds(row) == {"frontend", "infra"}

    def test_a_folder_on_disk_written_without_a_slash_has_a_kind(self, tmp_path: Path) -> None:
        (tmp_path / "frontend" / "app").mkdir(parents=True)

        assert TicketPilots(tmp_path).kinds(self._row("T2.01", "`frontend/app`")) == {"frontend"}

    def test_each_new_kind_has_one_pilot_with_the_fewest_prerequisites(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.01", "`frontend/app/`", ["T2.02"]),
            self._row("T2.02", "`frontend/app/`"),
            self._row("T2.03", "`infra/helm/`", ["T2.04"]),
            self._row("T2.04", "`infra/compose/`"),
        ]
        earlier = [self._row("T1.01", "`backend/a/`")]

        assert TicketPilots(tmp_path).pilots(phase, earlier, set()) == ["T2.02", "T2.04"]

    def test_the_prerequisites_counted_are_those_of_the_longest_chain(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.01", "`docs/`"),
            self._row("T2.02", "`docs/`"),
            self._row("T2.03", "`docs/`", ["T2.01"]),
            self._row("T2.04", "`frontend/app/`", ["T2.03"]),
            self._row("T2.05", "`frontend/app/`", ["T2.01", "T2.02"]),
        ]

        assert TicketPilots(tmp_path).pilots(phase, [], set()) == ["T2.05"]

    def test_a_prerequisite_of_an_earlier_phase_is_not_counted(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.01", "`docs/`"),
            self._row("T2.02", "`frontend/app/`", ["T2.01"]),
            self._row("T2.03", "`frontend/app/`", ["T1.01", "T1.02"]),
        ]
        earlier = [self._row("T1.01", "`docs/`"), self._row("T1.02", "`docs/`")]

        assert TicketPilots(tmp_path).pilots(phase, earlier, {"T1.01", "T1.02"}) == ["T2.03"]

    def test_a_tie_on_prerequisites_goes_to_the_fewest_areas(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.01", "`frontend/app/`, `docs/`"),
            self._row("T2.02", "`frontend/app/`"),
        ]

        assert TicketPilots(tmp_path).pilots(phase, [], set()) == ["T2.02"]

    def test_a_tie_on_prerequisites_and_areas_goes_to_the_lowest_number(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.03", "`frontend/app/`"),
            self._row("T2.02", "`frontend/portal/`"),
        ]

        assert TicketPilots(tmp_path).pilots(phase, [], set()) == ["T2.02"]

    def test_a_kind_of_an_earlier_phase_has_no_pilot(self, tmp_path: Path) -> None:
        phase = [self._row("T2.01", "`frontend/app/`"), self._row("T2.02", "`infra/helm/`")]
        earlier = [self._row("T1.01", "`frontend/portal/`")]

        assert TicketPilots(tmp_path).pilots(phase, earlier, set()) == ["T2.02"]

    def test_a_kind_with_a_merged_ticket_has_no_pilot(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.01", "`frontend/app/`"),
            self._row("T2.02", "`frontend/app/`", ["T2.01"]),
            self._row("T2.03", "`infra/helm/`"),
        ]

        assert TicketPilots(tmp_path).pilots(phase, [], {"T2.02"}) == ["T2.03"]

    @pytest.mark.parametrize(
        "merged",
        [
            {"T2.01", "T2.02"},
            {"T2.03"},
        ],
    )
    def test_no_pilot_is_left_once_every_new_kind_is_rehearsed(self, tmp_path: Path, merged: Set[str]) -> None:
        phase = [
            self._row("T2.01", "`frontend/app/`"),
            self._row("T2.02", "`infra/helm/`"),
            self._row("T2.03", "`frontend/app/`, `infra/helm/`"),
        ]

        assert TicketPilots(tmp_path).pilots(phase, [], merged) == []

    def test_a_ticket_that_is_the_pilot_of_two_kinds_is_given_once(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.01", "`frontend/app/`, `infra/helm/`"),
            self._row("T2.02", "`frontend/app/`", ["T2.01"]),
        ]

        assert TicketPilots(tmp_path).pilots(phase, [], set()) == ["T2.01"]

    def test_the_pilots_are_sorted_by_phase_and_number(self, tmp_path: Path) -> None:
        phase = [
            self._row("T2.01", "`docs/`"),
            self._row("T2.09", "`backend/a/`"),
            self._row("T2.10", "`frontend/app/`"),
            self._row("T2.02", "`infra/helm/`"),
        ]

        assert TicketPilots(tmp_path).pilots(phase, [], set()) == ["T2.02", "T2.09", "T2.10"]

    @pytest.mark.parametrize(
        "where",
        ["`docs/`", "`mkdocs.yml`", "`src/a.py`", "Somewhere."],
    )
    def test_a_phase_with_no_kind_of_area_has_no_pilot(self, tmp_path: Path, where: str) -> None:
        assert TicketPilots(tmp_path).pilots([self._row("T2.01", where)], [], set()) == []
