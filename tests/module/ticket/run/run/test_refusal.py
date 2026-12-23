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
from hscaffold.module.ticket.exception import SETicketPlanNotApproved
from hscaffold.module.ticket.run.exception import SETicketRunPathMissing, SETicketRunTaskFailed
from hscaffold.module.ticket.run.factory.factory import TicketRunFactory
from hscaffold.module.ticket.run.run import TicketRun
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_limit, a_task, git, worktrees, write_approved_plan
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketRunRefusal:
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

    def test_a_plan_not_approved_is_refused_before_any_agent(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks, approved=False)
        before = self._snapshot(root)
        runner, adapter = self._runner(root, tmp_path / "stand-in", tasks)
        with pytest.raises(SETicketPlanNotApproved):
            asyncio.run(runner.execute())
        assert adapter.runs() == []
        assert not self._journal(root).exists()
        assert self._snapshot(root) == before
        assert len(worktrees(root)) == 1
        assert runner.exit_code == ExitCode.FAILURE

    def test_a_plan_not_approved_is_refused_in_a_folder_that_is_no_git_repository(self, tmp_path: Path) -> None:
        root = tmp_path / "plain"
        root.mkdir()
        tasks = self._plan()
        write_approved_plan(root, tasks, approved=False)
        before = self._snapshot(root)
        runner, adapter = self._runner(root, tmp_path / "stand-in", tasks)
        with pytest.raises(SETicketPlanNotApproved):
            asyncio.run(runner.execute())
        assert adapter.runs() == []
        assert self._snapshot(root) == before

    def test_a_missing_path_of_the_plan_is_refused_before_any_agent(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = [a_task("K01"), a_task("K02", brief="Read [the page](docs/specs/missing-page.md) first.")]
        write_approved_plan(root, tasks)
        runner, adapter = self._runner(root, tmp_path / "stand-in", tasks)
        with pytest.raises(SETicketRunPathMissing):
            asyncio.run(runner.execute())
        assert adapter.runs() == []
        assert len(worktrees(root)) == 1

    def test_a_task_that_fails_twice_stops_the_run_and_keeps_the_waves_before_it(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path / "checkout")
        tasks = self._plan()
        write_approved_plan(root, tasks)
        failure: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "It cannot be done."}}
        runner, adapter = self._runner(root, tmp_path / "stand-in", tasks, {"K02": [failure, dict(failure)]})
        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(runner.execute())
        started = [line["task"] for line in adapter.runs() if line["event"] == "start"]
        assert started.count("K02") == 2
        assert "K03" not in started
        assert (root / "src" / "k01.py").is_file()
        assert not (root / "src" / "k03.py").exists()
        journal = self._journal(root).journal()
        assert journal is not None
        states = {task.id: task.state.value for task in journal.tasks}
        assert states["K01"] == "integrated"
        assert states["K03"] == "pending"
        assert runner.exit_code == ExitCode.FAILURE
        kept = WorktreeFolder(root, TICKET).keep.kept()
        assert [path.name for path in kept] == [f"{TICKET}-K02"]
        assert len(worktrees(root)) == 2
