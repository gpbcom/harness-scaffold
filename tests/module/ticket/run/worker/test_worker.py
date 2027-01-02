from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.exception import SEHandoffMissingError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.orchestrator.throttle.config import OrchestratorThrottleConfig
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.model.module.ticket.timing.step.step import AgentStep
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.prompt.prompt import WorkerPrompt
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from hscaffold.module.ticket.timing.step.step import TicketSteps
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

    def _steps(self, root: Path) -> List[AgentStep]:
        return TicketSteps(root / TicketFlow.TICKETS_FOLDER / TICKET).steps()

    def _worker_with_catalog(
        self, root: Path, task: PlanTask, turn_limit: Optional[int]
    ) -> Tuple[TaskWorker, StandInWorkerAdapter]:
        names = {AgentTier.STRONG: "big-model", AgentTier.MID: "mid-model", AgentTier.LIGHT: "small-model"}
        catalog = ProviderCatalog.model_validate(
            {
                "provider": "stand-in-provider",
                "version": "1",
                "tiers": {tier.value: name for tier, name in names.items()},
                "models": [{"name": name, "turn-limit": turn_limit} for name in names.values()],
            }
        )

        class CatalogAdapter(StandInWorkerAdapter):
            def catalog(self) -> Optional[ProviderCatalog]:
                return catalog

        folder = WorktreeFolder(root, TICKET).path
        adapter = CatalogAdapter(folder, root, [task])
        return TaskWorker(root, TICKET, task, adapter, self._load(), ""), adapter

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
        assert rows[0].model_dump()["tokens"] == {"model-a": 120}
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

    def test_a_run_records_one_step_of_its_call_with_what_the_adapter_gives(self, root: Path) -> None:
        task = a_task("K01", agent="implementer", files=["src/new.py"])
        worker, adapter = self._worker(root, task)
        self._execute(worker)
        assert worker.call is not None
        assert worker.request is not None
        steps = self._steps(root)
        assert len(steps) == 1
        assert steps[0].call_id == worker.call.call_id
        assert steps[0].task == worker.call.task
        assert steps[0].agent == worker.call.agent
        assert steps[0].provider is None
        assert steps[0].model == adapter.model_for_tier(worker.request.tier)
        assert steps[0].reasoning is None
        assert steps[0].turns is None

    def test_the_step_names_the_provider_of_the_adapter_catalogue(self, root: Path) -> None:
        worker, _ = self._worker_with_catalog(root, a_task("K01", agent="implementer", files=["src/new.py"]), 30)
        self._execute(worker)
        steps = self._steps(root)
        assert [step.provider for step in steps] == ["stand-in-provider"]
        assert [step.model for step in steps] == ["mid-model"]

    def test_the_request_of_the_worker_is_the_one_the_agent_ran_with(self, root: Path) -> None:
        worker, adapter = self._worker(root, a_task("K01", files=["src/new.py"]))
        assert worker.request is None
        self._execute(worker)
        assert adapter.requests == [worker.request]

    def test_an_agent_that_fails_to_run_still_records_its_step(self, root: Path) -> None:
        task = a_task("K01", files=["src/new.py"])
        adapter = StandInAiToolAdapter(with_headless=False)
        worker = TaskWorker(root, TICKET, task, adapter, self._load(), "")
        self._execute(worker)
        assert worker.problem != ""
        assert worker.call is not None
        assert worker.request is not None
        steps = self._steps(root)
        assert [step.call_id for step in steps] == [worker.call.call_id]
        assert steps[0].model == adapter.model_for_tier(worker.request.tier)

    def test_the_timings_are_still_written_beside_the_step(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        self._execute(worker)
        assert worker.call is not None
        assert self._rows(root) == [worker.call]
        assert [step.call_id for step in self._steps(root)] == [worker.call.call_id]

    def test_a_worker_without_a_worktree_records_no_step(self, root: Path) -> None:
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))
        asyncio.run(worker.run())
        assert worker.request is None
        assert self._steps(root) == []

    def test_the_turn_limit_of_the_catalogue_is_passed_to_the_agent(self, root: Path) -> None:
        worker, adapter = self._worker_with_catalog(root, a_task("K01", files=["src/new.py"]), 30)
        self._execute(worker)
        request = adapter.requests[0]
        assert request.max_turns == 30
        assert AgentRunRequestBuilder.TURN_LIMIT_LINE.format(max_turns=30) in request.prompt
        assert request.timeout_s == TaskWorker.TIMEOUT_S
        assert request.prompt.endswith(AgentRunRequestBuilder.TIME_LIMIT_LINE.format(timeout_s=TaskWorker.TIMEOUT_S))

    @pytest.mark.parametrize("with_catalog", [False, True], ids=["no-catalogue", "no-limit-in-catalogue"])
    def test_without_a_turn_limit_the_prompt_ends_with_the_time_limit_only(
        self, root: Path, with_catalog: bool
    ) -> None:
        task = a_task("K01", files=["src/new.py"])
        worker, adapter = self._worker_with_catalog(root, task, None) if with_catalog else self._worker(root, task)
        self._execute(worker)
        assert worker.request is not None
        assert worker.request.max_turns is None
        time_line = AgentRunRequestBuilder.TIME_LIMIT_LINE.format(timeout_s=TaskWorker.TIMEOUT_S)
        assert adapter.requests[0].prompt == WorkerPrompt().worker(TICKET, task, "").strip() + "\n\n" + time_line

    def test_the_throttle_wait_of_the_agent_is_written_to_the_journal_of_the_run(
        self, root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        throttle = {"max-running": 1, "max-starts-per-minute": 0, "wait-limit-s": 1}
        settings = a_config().model_dump(mode="json", by_alias=True, exclude_none=True)
        settings["orchestrator"] = {"throttle": throttle}
        (root / "harness.yaml").write_text(yaml.safe_dump(settings), encoding="utf-8")
        recorder = JournalRecorder(root / ".git", TICKET)
        recorder.begin(["src/new.py"], [{"id": "K01", "title": "One", "brief": "Build K01."}])
        config = OrchestratorThrottleConfig.model_validate(throttle)
        holder = MachineThrottle(config, "holder", folder=home / ".hscaffold" / "throttle")
        held = holder.try_take("K00")
        assert isinstance(held, ThrottleSlot)
        worker, _ = self._worker(root, a_task("K01", files=["src/new.py"]))

        try:
            self._execute(worker)
        finally:
            holder.give_back(held)

        waits = [event for event in recorder.events() if event.kind == JournalEventKind.THROTTLE_WAIT]
        assert [event.task for event in waits] == ["K01"]
        assert waits[0].waited_s is not None
        assert waits[0].waited_s >= 1
