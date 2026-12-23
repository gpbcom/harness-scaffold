from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import SETicketPlanStale
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.push.approval.exception import SETicketPushAwaiting
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from hscaffold.module.ticket.run.factory.factory import TicketRunFactory
from hscaffold.module.ticket.run.run import TicketRun
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_limit, a_task, git, worktrees, write_approved_plan
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketRunResume:
    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in sorted(root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }

    def _plan(self) -> List[PlanTask]:
        return [
            a_task("K01"),
            a_task("K02", depends_on=["K01"]),
            a_task("K03", depends_on=["K02"]),
        ]

    def _runner(
        self,
        root: Path,
        stand_in: Path,
        tasks: List[PlanTask],
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
    ) -> Tuple[TicketRun, StandInWorkerAdapter]:
        adapter = StandInWorkerAdapter(stand_in, root, tasks, steps)
        runner = TicketRunFactory(root, TICKET, adapter=adapter, limit=a_limit()).create()
        return runner, adapter

    def _journal(self, root: Path) -> JournalRecorder:
        common = Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir"))
        return JournalRecorder(common, TICKET)

    def _approve_again(self, root: Path, tasks: List[PlanTask]) -> None:
        write_approved_plan(root, tasks)
        with pytest.raises(SETicketPlanStale):
            asyncio.run(PlanApprovalGate(root).check(TICKET))
        write_approved_plan(root, tasks)

    def _started(self, adapter: StandInWorkerAdapter) -> List[JsonValue]:
        return [line["task"] for line in adapter.runs() if line["event"] == "start"]

    def _resumed(self, root: Path) -> int:
        events = TicketProgressFile(root / "docs" / "tickets" / TICKET).events()
        return len([event for event in events if event.startswith("Resumed")])

    def _states(self, root: Path) -> Dict[str, str]:
        journal = self._journal(root).journal()
        assert journal is not None
        return {task.id: task.state.value for task in journal.tasks}

    def test_a_second_run_of_a_finished_ticket_starts_no_agent_and_changes_nothing(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        first, _ = self._runner(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        before = self._snapshot(root)
        second, adapter = self._runner(root, tmp_path / "second", tasks)
        with pytest.raises(SETicketPushAwaiting):
            asyncio.run(second.execute())
        assert adapter.runs() == []
        assert self._snapshot(root) == before
        assert second.exit_code != ExitCode.SUCCESS
        assert set(self._states(root).values()) == {"integrated"}

    def test_a_run_after_a_stop_in_wave_two_does_not_run_wave_one_again(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        failure: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "It cannot be done."}}
        first, _ = self._runner(root, tmp_path / "first", tasks, {"K02": [failure, dict(failure)]})
        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(first.execute())
        assert self._resumed(root) == 0
        second, adapter = self._runner(root, tmp_path / "second", tasks)
        asyncio.run(second.execute())
        assert "K01" not in self._started(adapter)
        assert self._resumed(root) == 1
        assert set(self._states(root).values()) == {"integrated"}
        assert second.exit_code == ExitCode.SUCCESS

    def test_a_worktree_left_by_a_killed_run_is_removed(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        asyncio.run(WorktreeFolder(root, TICKET).create("K02"))
        assert len(worktrees(root)) == 2
        runner, _ = self._runner(root, tmp_path / "stand-in", tasks)
        asyncio.run(runner.execute())
        assert len(worktrees(root)) == 1

    def test_a_plan_changed_and_approved_again_runs_only_the_tasks_that_changed(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        first, _ = self._runner(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        changed = [
            a_task("K01"),
            a_task("K02", depends_on=["K01"], brief="Do the work of K02, differently."),
            a_task("K03", depends_on=["K02"]),
            a_task("K04", depends_on=["K03"]),
        ]
        self._approve_again(root, changed)
        second, adapter = self._runner(root, tmp_path / "second", changed)
        asyncio.run(second.execute())
        started = self._started(adapter)
        assert "K01" not in started
        assert "K02" in started
        assert "K04" in started
        assert set(self._states(root).values()) == {"integrated"}

    def test_the_files_of_the_first_run_stay_in_the_journal(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        first, _ = self._runner(root, tmp_path / "first", tasks)
        asyncio.run(first.execute())
        changed = [*tasks, a_task("K04", depends_on=["K03"])]
        self._approve_again(root, changed)
        second, _ = self._runner(root, tmp_path / "second", changed)
        asyncio.run(second.execute())
        journal = self._journal(root).journal()
        assert journal is not None
        assert {"src/k01.py", "src/k02.py", "src/k03.py", "src/k04.py"} <= set(journal.own_files)
