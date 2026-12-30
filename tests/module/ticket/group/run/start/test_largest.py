from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from tests.module.ticket.group.run.helpers import SLEEP_S, a_project, overlapped, task_of
from tests.module.ticket.run.helpers import a_console, a_limit
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestGroupRunLargestSet:
    FILES: Dict[str, List[str]] = {
        "T1.01": ["src/a.py", "src/b.py"],
        "T1.02": ["src/a.py"],
        "T1.03": ["src/b.py"],
    }

    def _group(
        self,
        tmp_path: Path,
        files: Dict[str, List[str]],
        refs: List[str],
        prerequisites: Optional[Dict[str, List[str]]] = None,
    ) -> Tuple[Path, TicketGroupRun]:
        root, tasks = a_project(tmp_path, files, prerequisites)
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            task_of(ticket_id): [{"sleep-s": SLEEP_S}] for ticket_id in refs
        }
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        return root, TicketGroupRun(root, refs, console=a_console(), adapter=adapter, limit=a_limit())

    def test_the_two_tickets_that_share_no_file_start_together_rather_than_the_first_one(self, tmp_path: Path) -> None:
        _, run = self._group(tmp_path, self.FILES, list(self.FILES))
        asyncio.run(run.execute())
        assert run.started == ["T1.02", "T1.03"]
        assert overlapped(run.timeline, "T1.02", "T1.03")

    @pytest.mark.parametrize("needed", ["T1.01", "T1.02"])
    def test_between_sets_of_one_size_the_ticket_with_the_most_work_after_it_is_taken(
        self, tmp_path: Path, needed: str
    ) -> None:
        files = {"T1.01": ["src/a.py"], "T1.02": ["src/a.py"], "T1.03": ["src/c.py"], "T1.04": ["src/d.py"]}
        _, run = self._group(tmp_path, files, ["T1.01", "T1.02"], {"T1.03": [needed], "T1.04": [needed]})
        asyncio.run(run.execute())
        assert run.started == [needed]

    def test_running_again_starts_nothing_twice(self, tmp_path: Path) -> None:
        root, first = self._group(tmp_path, self.FILES, list(self.FILES))
        asyncio.run(first.execute())
        assert first.started == ["T1.02", "T1.03"]
        adapter = StandInWorkerAdapter(tmp_path / "stand-in-again", root, [])
        second = TicketGroupRun(root, list(self.FILES), console=a_console(), adapter=adapter, limit=a_limit())
        asyncio.run(second.execute())
        assert second.started == []
        assert adapter.runs() == []
