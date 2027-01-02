from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from tests.module.ticket.group.run.helpers import a_project
from tests.module.ticket.run.helpers import a_config, a_console, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

HELD_PREFIX = "Held by the start rule: "
STARTED = "Build run started"


class TestQueue:
    def _project(
        self,
        tmp_path: Path,
        files: Dict[str, List[str]],
        prerequisites: Optional[Dict[str, List[str]]] = None,
        unapproved: Optional[List[str]] = None,
    ) -> Tuple[Path, StandInWorkerAdapter]:
        root, tasks = a_project(tmp_path, files, prerequisites, unapproved)
        HarnessConfigFile().write(a_config(), root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "No language, so the done check of a run needs no tool")
        return root, StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)

    def _run(self, root: Path, refs: List[str], adapter: StandInWorkerAdapter) -> TicketGroupRun:
        run = TicketGroupRun(root, refs, console=a_console(), adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        return run

    def _events(self, root: Path, ticket_id: str) -> List[str]:
        return TicketProgressFile(root / "docs" / "tickets" / ticket_id).events()

    def _queued(self, root: Path, ticket_id: str) -> List[str]:
        events = self._events(root, ticket_id)
        return [event for event in events if event.startswith(HELD_PREFIX) or event == STARTED]

    @pytest.mark.parametrize("refs", [["T1.02"], ["T1.02", "T1.03"]])
    def test_the_refusal_of_a_held_approved_ticket_is_recorded_once_over_two_runs(
        self, tmp_path: Path, refs: List[str]
    ) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"], "T1.03": ["src/c.py"]}
        needed = {"T1.02": ["T1.01"], "T1.03": ["T1.01"]}
        root, adapter = self._project(tmp_path, files, needed)
        first = self._run(root, refs, adapter)
        expected = [HELD_PREFIX + reason for reason in first.held["T1.02"]]
        assert self._queued(root, "T1.02") == expected
        second = self._run(root, refs, StandInWorkerAdapter(tmp_path / "again", root, []))
        assert second.held["T1.02"] == first.held["T1.02"]
        assert self._queued(root, "T1.02") == expected

    def test_a_held_ticket_whose_plan_is_not_approved_has_no_recorded_refusal(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"], "T1.03": ["src/c.py"]}
        needed = {"T1.02": ["T1.01"], "T1.03": ["T1.01"]}
        root, adapter = self._project(tmp_path, files, needed, unapproved=["T1.02"])
        run = self._run(root, ["T1.02", "T1.03"], adapter)
        assert sorted(run.held) == ["T1.02", "T1.03"]
        assert self._queued(root, "T1.02") == []
        assert self._queued(root, "T1.03") == [HELD_PREFIX + reason for reason in run.held["T1.03"]]

    @pytest.mark.parametrize("refs", [["T1.01"], ["T1.01", "T1.02"]])
    def test_the_start_of_each_build_run_is_recorded_once(self, tmp_path: Path, refs: List[str]) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        root, adapter = self._project(tmp_path, files)
        self._run(root, refs, adapter)
        for ticket_id in refs:
            assert self._queued(root, ticket_id) == [STARTED]

    def test_a_second_run_that_starts_nothing_records_no_start(self, tmp_path: Path) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"]}
        root, adapter = self._project(tmp_path, files)
        self._run(root, ["T1.01", "T1.02"], adapter)
        second = self._run(root, ["T1.01", "T1.02"], StandInWorkerAdapter(tmp_path / "again", root, []))
        assert second.started == []
        assert self._queued(root, "T1.01") == [STARTED]
