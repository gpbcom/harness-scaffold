from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffMissingError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from hscaffold.module.ticket.timing.timing import TicketTimings
from tests.core.git.sample_repository import SampleRepository
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter
from tests.module.ticket.run.helpers import TICKET, a_config, a_task, git, worktrees
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

Steps = Dict[str, List[Dict[str, JsonValue]]]


class TestTaskWorker:
    def _load(self, text: str = "") -> TicketTestLoad:
        class FixedLoad(TicketTestLoad):
            async def check(self, folder: Path, task: PlanTask) -> str:
                return text

        return FixedLoad(a_config())

    def _worker(
        self,
        root: Path,
        task: PlanTask,
        steps: Optional[Steps] = None,
        text: str = "",
        instruction: str = "",
    ) -> Tuple[TaskWorker, StandInWorkerAdapter]:
        folder = WorktreeFolder(root, TICKET).path
        adapter = StandInWorkerAdapter(folder, root, [task], steps)
        worker = TaskWorker(root, TICKET, task, adapter, self._load(text), instruction)
        return worker, adapter

    def _execute(self, worker: TaskWorker) -> None:
        asyncio.run(worker.execute())

    def _rows(self, root: Path) -> List[AgentCall]:
        return TicketTimings(root / TicketFlow.TICKETS_FOLDER / TICKET).calls()

    def _worker_with_tokens(self, root: Path, task: PlanTask, tokens: Optional[Dict[str, int]]) -> TaskWorker:
        class TokenAdapter(StandInWorkerAdapter):
            def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
                output = super().read_output(stdout, stderr, exit_code)
                return output.model_copy(update={"tokens": tokens})

        folder = WorktreeFolder(root, TICKET).path
        adapter = TokenAdapter(folder, root, [task])
        return TaskWorker(root, TICKET, task, adapter, self._load(), "")

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path)

    def test_the_agent_runs_in_a_folder_beside_the_checkout_never_in_it(self, root: Path) -> None:
        worker, adapter = self._worker(root, a_task("K01", files=["src/new.py"]))
        self._execute(worker)
        folder = Path(str(adapter.runs()[0]["folder"])).resolve()
        assert folder != root
        assert root not in folder.parents

    def test_the_hand_off_holds_only_the_task_changes_and_the_checkout_is_unchanged(self, root: Path) -> None:
        (root / "notes.txt").write_text("uncommitted\n", encoding="utf-8")
        before = git(root, "status", "--porcelain", "--", ".", ":!docs")
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        self._execute(worker)
        assert worker.handoff is not None
        assert worker.handoff.files == ["src/new.py"]
        assert worker.handoff.status == HandoffStatus.DONE
        assert worker.problem == ""
        assert git(root, "status", "--porcelain", "--", ".", ":!docs") == before

    def test_the_worktree_starts_with_the_uncommitted_work_of_the_checkout(self, root: Path) -> None:
        (root / "notes.txt").write_text("uncommitted\n", encoding="utf-8")
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))

        async def started() -> str:
            await worker.initialize()
            try:
                assert worker.worktree is not None
                return (worker.worktree.path / "notes.txt").read_text(encoding="utf-8")
            finally:
                await worker.close()

        assert asyncio.run(started()) == "uncommitted\n"

    def test_an_instruction_reaches_the_prompt(self, root: Path) -> None:
        worker, adapter = self._worker(root, a_task("K01", files=["src/new.py"]), instruction="INSTRUCTION-MARKER")
        self._execute(worker)
        assert "INSTRUCTION-MARKER" in adapter.requests[0].prompt

    @pytest.mark.parametrize(
        ("agent", "tier"),
        [
            ("test-writer", AgentTier.MID),
            ("implementer", AgentTier.MID),
            ("frontend-implementer", AgentTier.MID),
            ("doc-writer", AgentTier.LIGHT),
        ],
    )
    def test_each_agent_kind_runs_on_its_tier(self, root: Path, agent: str, tier: AgentTier) -> None:
        worker, adapter = self._worker(root, a_task("K01", agent=agent, files=["src/new.py"]))
        self._execute(worker)
        assert [request.tier for request in adapter.requests] == [tier]

    def test_a_blocked_answer_gives_a_blocked_hand_off_with_its_entries(self, root: Path) -> None:
        steps: Steps = {"K01": [{"answer": {"status": "blocked", "blocked-by": ["src/app.py: change it"]}}]}
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]), steps)
        self._execute(worker)
        assert worker.handoff is not None
        assert worker.handoff.status == HandoffStatus.BLOCKED
        assert worker.handoff.blocked_by == ["src/app.py: change it"]

    def test_a_blocked_answer_with_no_entry_gives_a_problem(self, root: Path) -> None:
        steps: Steps = {"K01": [{"answer": {"status": "blocked", "blocked-by": []}}]}
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]), steps)
        self._execute(worker)
        assert worker.handoff is None
        assert worker.problem != ""

    @pytest.mark.parametrize(
        "answer",
        [{"status": "failed", "problem": "It did not work."}, {"status": "no-such-status"}],
        ids=["failed", "unreadable"],
    )
    def test_a_failed_or_unreadable_answer_gives_a_problem_and_no_hand_off(
        self, root: Path, answer: Dict[str, JsonValue]
    ) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]), {"K01": [{"answer": answer}]})
        self._execute(worker)
        assert worker.handoff is None
        assert worker.problem != ""

    def test_an_agent_that_commits_gives_a_problem_and_no_hand_off(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]), {"K01": [{"commit": True}]})
        self._execute(worker)
        assert worker.handoff is None
        assert worker.problem != ""

    def test_tests_that_do_not_load_give_a_problem_and_leave_no_pending_hand_off(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", agent="test-writer", files=["tests/test_new.py"]), text="BROKEN")
        self._execute(worker)
        assert worker.handoff is None
        assert "BROKEN" in worker.problem
        with pytest.raises(SEHandoffMissingError):
            asyncio.run(HandoffFile(root, TICKET).load("K01"))

    def test_tests_that_load_give_a_hand_off(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", agent="test-writer", files=["tests/test_new.py"]))
        self._execute(worker)
        assert worker.handoff is not None
        assert worker.problem == ""

    def test_the_files_of_an_implementer_are_not_loaded(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", agent="implementer", files=["src/new.py"]), text="BROKEN")
        self._execute(worker)
        assert worker.handoff is not None
        assert worker.problem == ""

    def test_no_worktree_is_left_after_execute(self, root: Path) -> None:
        before = worktrees(root)
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        self._execute(worker)
        assert worktrees(root) == before

    @pytest.mark.parametrize(
        "steps",
        [{"K01": [{"answer": {"status": "failed", "problem": "No."}}]}, {"K01": [{"commit": True}]}],
        ids=["failed", "committed"],
    )
    def test_the_worktree_is_kept_after_execute_without_a_hand_off(self, root: Path, steps: Steps) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]), steps)
        self._execute(worker)
        assert worker.worktree is not None
        assert WorktreeFolder(root, TICKET).keep.kept() == [worker.worktree.path.resolve()]

    def test_the_worktree_is_kept_when_the_run_raises(self, root: Path) -> None:
        steps: Steps = {"K01": [{"write": {".git": "not a git file"}}]}
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]), steps)
        with pytest.raises(SEGitError):
            self._execute(worker)
        assert worker.worktree is not None
        assert WorktreeFolder(root, TICKET).keep.kept() == [worker.worktree.path.resolve()]

    def test_close_is_safe_when_initialize_never_ran(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        asyncio.run(worker.close())
        assert worker.worktree is None

    def test_a_done_task_leaves_one_row_with_its_tokens(self, root: Path) -> None:
        task = a_task("K01", agent="implementer", files=["src/new.py"])
        worker = self._worker_with_tokens(root, task, {"model-a": 120})
        self._execute(worker)
        rows = self._rows(root)
        assert len(rows) == 1
        assert rows[0].tokens == {"model-a": 120}
        assert rows[0].task == "K01"
        assert rows[0].agent == "implementer"
        assert rows[0].started <= rows[0].ended

    def test_an_output_without_tokens_leaves_not_known(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        self._execute(worker)
        rows = self._rows(root)
        assert len(rows) == 1
        assert rows[0].tokens is None

    def test_a_failed_status_still_leaves_one_row_with_not_known(self, root: Path) -> None:
        steps: Steps = {"K01": [{"answer": {"status": "failed", "problem": "No."}}]}
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]), steps)
        self._execute(worker)
        rows = self._rows(root)
        assert len(rows) == 1
        assert rows[0].tokens is None

    def test_an_agent_that_cannot_answer_still_leaves_one_row_with_not_known(self, root: Path) -> None:
        task = a_task("K01", files=["src/new.py"])
        adapter = StandInAiToolAdapter(script="pass")
        worker = TaskWorker(root, TICKET, task, adapter, self._load(), "")
        self._execute(worker)
        assert worker.problem != ""
        rows = self._rows(root)
        assert len(rows) == 1
        assert rows[0].tokens is None

    def test_two_workers_of_the_same_task_leave_two_rows_with_different_call_ids(self, root: Path) -> None:
        task = a_task("K01", files=["src/new.py"])
        first, _ = self._worker(root, task)
        self._execute(first)
        second, _ = self._worker(root, task)
        self._execute(second)
        rows = self._rows(root)
        assert len(rows) == 2
        assert rows[0].call_id != rows[1].call_id

    def test_the_call_of_the_worker_is_the_recorded_call(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        self._execute(worker)
        assert worker.call is not None
        assert self._rows(root) == [worker.call]

    def test_a_worker_without_a_worktree_records_nothing(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        asyncio.run(worker.run())
        assert worker.call is None
        assert self._rows(root) == []
