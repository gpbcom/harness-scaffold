from __future__ import annotations

import asyncio
import logging
import shutil
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind
from hscaffold.model.module.board.release.definition.status.status import ReleaseStatus
from hscaffold.module.board.board.outline.outline import BoardOutline
from hscaffold.module.board.release.definition.listing.listing import ReleaseListing
from tests.module.board.release.definition.listing.helpers import (
    PHASES_FOLDER,
    a_project,
    close_in_cache,
    git,
    merge_ticket,
    repository_state,
    write_harness,
    write_page,
)
from tests.module.lifecycle.tty import TtyProbe


class TestReleaseListingStatuses:
    def _listing(self, root: Path, probe: TtyProbe) -> ReleaseListing:
        config = HarnessConfigFile().load(root / "harness.yaml")
        return ReleaseListing(root, config, TerminalConsole(probe=probe))

    def _statuses(self, root: Path, probe: TtyProbe) -> Optional[List[ReleaseStatus]]:
        return asyncio.run(self._listing(root, probe).statuses())

    def _definition(self, step_kind: str, step: List[str]) -> ReleaseDefinition:
        return ReleaseDefinition(version="1.0.0", name="Alpha", step_kind=ReleaseStepKind(step_kind), step=step, line=5)

    def test_a_project_without_the_page_has_no_statuses(self, tmp_path: Path) -> None:
        write_harness(tmp_path)
        probe = TtyProbe()

        assert self._statuses(tmp_path, probe) is None
        assert probe.output.getvalue() == ""

    def test_a_refused_page_has_no_statuses_and_is_only_warned_about(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = a_project(tmp_path)
        write_page(root, ["| 1.0.0 | Alpha | P7 | |"])
        probe = TtyProbe()

        with caplog.at_level(logging.WARNING):
            statuses = self._statuses(root, probe)

        assert statuses is None
        assert probe.output.getvalue() == ""
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_the_statuses_are_in_page_order_and_change_nothing(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, merged=["T1.01", "T1.02"])
        git(root, "tag", "v1.0.0")
        write_page(
            root,
            ["| 1.0.0 | Alpha | P1 | |", "| 2.0.0 | Beta | T1.01 | |", "| 3.0.0 | Gamma | P2 | |"],
        )
        before = repository_state(root)
        probe = TtyProbe()

        statuses = self._statuses(root, probe)

        assert statuses is not None
        assert [(status.definition.version, status.state.value, status.left) for status in statuses] == [
            ("1.0.0", "released", []),
            ("2.0.0", "reached", []),
            ("3.0.0", "pending", ["T2.01", "T2.02"]),
        ]
        assert probe.output.getvalue() == ""
        assert repository_state(root) == before

    def test_a_release_is_reached_once_the_last_ticket_of_its_phase_is_merged(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, merged=["T2.01"])
        write_page(root, ["| 1.0.0 | Alpha | P2 | |"])

        before = self._statuses(root, TtyProbe())
        merge_ticket(root, "T2.02")
        after = self._statuses(root, TtyProbe())

        assert before is not None
        assert after is not None
        assert (before[0].state.value, before[0].left) == ("pending", ["T2.02"])
        assert (after[0].state.value, after[0].left) == ("reached", [])

    def test_a_ticket_closed_in_the_board_cache_holds_no_release(self, tmp_path: Path) -> None:
        root = a_project(tmp_path, merged=["T1.01"])
        close_in_cache(root, "T1.02")
        write_page(root, ["| 1.0.0 | Alpha | P1 | |"])

        statuses = self._statuses(root, TtyProbe())

        assert statuses is not None
        assert statuses[0].state.value == "reached"

    @pytest.mark.parametrize(
        ("step_kind", "step", "expected"),
        [
            ("phase", ["P2"], ["T2.01", "T2.02"]),
            ("epic", ["E3.1"], ["T3.01", "T3.02"]),
            ("tickets", ["T3.01", "T1.02"], ["T1.02", "T3.01"]),
        ],
    )
    def test_the_tickets_of_a_step_are_their_board_records_in_roadmap_order(
        self, tmp_path: Path, step_kind: str, step: List[str], expected: List[str]
    ) -> None:
        root = a_project(tmp_path)

        records = self._listing(root, TtyProbe()).tickets(self._definition(step_kind, step))

        by_id = {record.roadmap_id: record for record in BoardOutline(root).records()}
        assert records == [by_id[ticket] for ticket in expected]

    def test_an_unreadable_roadmap_gives_no_ticket(self, tmp_path: Path) -> None:
        root = a_project(tmp_path)
        shutil.rmtree(root / PHASES_FOLDER)

        assert self._listing(root, TtyProbe()).tickets(self._definition("phase", ["P2"])) == []
