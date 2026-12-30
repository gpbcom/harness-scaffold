from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.module.ticket.group.run.run import TicketGroupRun
from tests.module.ticket.group.run.helpers import SLEEP_S, a_project, task_of
from tests.module.ticket.run.helpers import a_console, a_limit, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestGroupRunCap:
    CAP: int = 2
    FILES: Dict[str, List[str]] = {"T1.01": ["src/a.py"], "T1.02": ["src/b.py"], "T1.03": ["src/c.py"]}

    def _group(self, tmp_path: Path) -> TicketGroupRun:
        root, tasks = a_project(tmp_path, self.FILES)
        HarnessConfigFile().write_keys({"tickets.max-running": self.CAP}, root / "harness.yaml")
        git(root, "commit", "-q", "-a", "-m", "The team caps the tickets at once")
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            task_of(ticket_id): [{"sleep-s": SLEEP_S}] for ticket_id in self.FILES
        }
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        return TicketGroupRun(root, list(self.FILES), console=a_console(), adapter=adapter, limit=a_limit())

    def _most_at_once(self, timeline: List[Tuple[str, str]]) -> int:
        running = 0
        most = 0
        for event, _ in timeline:
            running += 1 if event == "start" else -1
            most = max(most, running)
        return most

    def test_no_more_tickets_than_the_cap_run_at_once_and_all_of_them_run(self, tmp_path: Path) -> None:
        run = self._group(tmp_path)
        asyncio.run(run.execute())
        assert self._most_at_once(run.timeline) == self.CAP
        assert run.started == list(self.FILES)
        assert run.held == {}

    def test_a_ticket_left_out_by_the_cap_is_held_with_the_cap_named(self, tmp_path: Path) -> None:
        run = self._group(tmp_path)

        async def reasons_while_running() -> Optional[List[str]]:
            going = asyncio.ensure_future(run.execute())
            while not going.done() and "T1.03" not in run.held:
                await asyncio.sleep(0.02)
            reasons = run.held.get("T1.03")
            await going
            return reasons

        assert asyncio.run(reasons_while_running()) == [TicketGroupRun.CAP_REASON.format(cap=self.CAP)]
