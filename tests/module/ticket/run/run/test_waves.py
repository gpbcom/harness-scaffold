from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.module.ticket.plan.arrangement.arrangement import PlanArrangement
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.run import TicketRun
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_limit, a_task, git, worktrees, write_approved_plan
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketRunWaves:
    def _plan(self) -> List[PlanTask]:
        return [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py"]),
            a_task("K03", agent="doc-writer", depends_on=["K02"], files=["docs/new.md"]),
        ]

    def _run(self, tmp_path: Path, tasks: List[PlanTask]) -> Tuple[Path, StandInWorkerAdapter, TicketRun]:
        root = SampleRepository().create(tmp_path)
        write_approved_plan(root, tasks)
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks)
        run = TicketRun(root, TICKET, adapter=adapter, limit=a_limit())
        return root, adapter, run

    def _git_dir(self, root: Path) -> Path:
        return Path(git(root, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())

    def test_the_run_ends_with_success_and_every_file_of_the_plan_is_in_the_working_tree(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root, _, run = self._run(tmp_path, tasks)
        asyncio.run(run.execute())
        assert run.exit_code == ExitCode.SUCCESS
        for task in tasks:
            for name in task.files:
                assert (root / name).is_file()

    def test_nothing_is_staged_and_no_commit_is_made(self, tmp_path: Path) -> None:
        root, _, run = self._run(tmp_path, self._plan())
        head = git(root, "rev-parse", "HEAD")
        asyncio.run(run.execute())
        assert git(root, "diff", "--cached", "--name-only").strip() == ""
        assert git(root, "rev-parse", "HEAD") == head

    def test_every_task_is_integrated_in_the_journal_of_the_git_directory(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root, _, run = self._run(tmp_path, tasks)
        asyncio.run(run.execute())
        journal = JournalRecorder(self._git_dir(root), TICKET).journal()
        assert journal is not None
        assert [task.state for task in journal.tasks] == [JournalTaskState.INTEGRATED] * 3

    def test_the_own_files_of_the_journal_start_with_the_folder_of_the_ticket(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root, _, run = self._run(tmp_path, tasks)
        asyncio.run(run.execute())
        journal = JournalRecorder(self._git_dir(root), TICKET).journal()
        assert journal is not None
        assert journal.own_files[0].startswith(f"docs/tickets/{TICKET}")
        for task in tasks:
            for name in task.files:
                assert name in journal.own_files

    def test_the_test_writer_ends_before_the_implementer_starts(self, tmp_path: Path) -> None:
        _, adapter, run = self._run(tmp_path, self._plan())
        asyncio.run(run.execute())
        events = [(item["event"], item["task"]) for item in adapter.runs()]
        assert events.index(("end", "K01")) < events.index(("start", "K02"))
        assert events.index(("end", "K02")) < events.index(("start", "K03"))

    def test_two_tasks_that_share_a_file_never_overlap(self, tmp_path: Path) -> None:
        tasks, _ = PlanArrangement().arrange(
            [
                a_task("K01", agent="test-writer", files=["tests/test_shared.py"]),
                a_task("K02", agent="test-writer", files=["tests/test_shared.py"]),
            ]
        )
        _, adapter, run = self._run(tmp_path, tasks)
        asyncio.run(run.execute())
        events = [(item["event"], item["task"]) for item in adapter.runs()]
        assert events.index(("end", "K01")) < events.index(("start", "K02"))

    def test_each_request_is_on_the_tier_of_its_kind(self, tmp_path: Path) -> None:
        _, adapter, run = self._run(tmp_path, self._plan())
        asyncio.run(run.execute())
        tiers = {request.task_id: request.tier.value for request in adapter.requests if request.task_id != TICKET}
        assert tiers == {"K01": "mid", "K02": "mid", "K03": "light"}

    @pytest.mark.parametrize("number", [1, 2, 3])
    def test_progress_holds_one_event_per_wave(self, tmp_path: Path, number: int) -> None:
        root, _, run = self._run(tmp_path, self._plan())
        asyncio.run(run.execute())
        events = TicketProgressFile(root / "docs" / "tickets" / TICKET).events()
        assert events.count(TicketRun.WAVE_EVENT.format(number=number, done=1, total=1)) == 1

    def test_a_later_wave_worker_sees_the_files_of_the_wave_before(self, tmp_path: Path) -> None:
        tasks = self._plan()
        root = SampleRepository().create(tmp_path)
        write_approved_plan(root, tasks)
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K02": [{"checkout": ["tests/test_new.py"]}],
            "K03": [{"checkout": ["tests/test_new.py", "src/new.py"]}],
        }
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        run = TicketRun(root, TICKET, adapter=adapter, limit=a_limit())
        asyncio.run(run.execute())
        assert run.exit_code == ExitCode.SUCCESS

    def test_the_plan_is_unchanged_but_for_its_push_line(self, tmp_path: Path) -> None:
        root, _, run = self._run(tmp_path, self._plan())
        path = root / "docs" / "tickets" / TICKET / "PLAN.md"
        before = path.read_text(encoding="utf-8").splitlines()
        asyncio.run(run.execute())
        after = path.read_text(encoding="utf-8").splitlines()
        assert [line for line in after if not line.startswith("**Push:**")] == [
            line for line in before if not line.startswith("**Push:**")
        ]

    def test_no_worktree_and_no_patch_file_is_left(self, tmp_path: Path) -> None:
        root, _, run = self._run(tmp_path, self._plan())
        before = worktrees(root)
        asyncio.run(run.execute())
        assert worktrees(root) == before
        assert list(tmp_path.rglob("*.patch")) == []
        assert not any((self._git_dir(root) / "hscaffold" / TICKET / "pending").glob("*"))
