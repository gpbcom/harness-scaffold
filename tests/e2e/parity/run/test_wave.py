from __future__ import annotations

# Standard library imports
import asyncio
import contextlib
import sys
from pathlib import Path
from typing import Callable, Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphFileShared, SEGraphTestsMissing
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.exception import SETicketPlanStale
from hscaffold.module.ticket.plan.approval.gate import PlanApprovalGate
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.run import TicketRun
from hscaffold.module.ticket.run.wave.wave import TicketWave
from tests.module.ticket.run.helpers import (
    TICKET,
    a_config,
    a_console,
    a_limit,
    a_task,
    a_ticket_run,
    git,
    worktrees,
    write_approved_plan,
)
from tests.module.ticket.run.load.stand_in_pack_set import StandInPackSet
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

ProjectMaker = Callable[[List[PlanTask]], Path]
FAILED: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "It cannot be done."}}
SLOW: Dict[str, JsonValue] = {"sleep-s": 1.5}


class TestWaveParity:
    def _chain(self) -> List[PlanTask]:
        return [a_task("K01"), a_task("K02", depends_on=["K01"])]

    def _started(self, adapter: StandInWorkerAdapter) -> List[JsonValue]:
        starts = [line for line in adapter.runs() if line["event"] == "start"]
        return [line["task"] for line in starts if line["agent"] not in ("reviewer", "explainer")]

    def _most_at_once(self, adapter: StandInWorkerAdapter) -> int:
        running = 0
        most = 0
        for line in adapter.runs():
            running += 1 if line["event"] == "start" else -1
            most = max(most, running)
        return most

    def _states(self, root: Path) -> Dict[str, str]:
        journal = JournalRecorder(root / ".git", TICKET).journal()
        assert journal is not None
        return {task.id: task.state.value for task in journal.tasks}

    def _stopped_in_wave_two(self, root: Path, stand_in: Path) -> None:
        _, run = a_ticket_run(root, stand_in, self._chain(), {"K02": [FAILED, FAILED]})
        with pytest.raises(SETicketRunTaskFailed):
            asyncio.run(run.execute())

    def _approve_again(self, root: Path, tasks: List[PlanTask]) -> None:
        write_approved_plan(root, tasks)
        with contextlib.suppress(SETicketPlanStale):
            asyncio.run(PlanApprovalGate(root).check(TICKET))
        write_approved_plan(root, tasks)

    def test_independent_tasks_run_at_once_and_a_dependent_one_waits_for_them(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-4``."""
        tasks = [a_task("K01"), a_task("K02"), a_task("K03", depends_on=["K01", "K02"])]
        root = sample_project(tasks)
        adapter, run = a_ticket_run(root, tmp_path / "stand-in", tasks, {"K01": [SLOW], "K02": [SLOW]})

        asyncio.run(run.execute())

        lines = [line for line in adapter.runs() if line["agent"] not in ("reviewer", "explainer")]
        events = [(line["event"], line["task"]) for line in lines]
        assert {event for event, _ in events[:2]} == {"start"}
        assert events.index(("start", "K03")) > max(events.index(("end", "K01")), events.index(("end", "K02")))

    def test_no_more_agents_run_at_once_than_the_limit_allows(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-4``."""
        tasks = [a_task("K01"), a_task("K02"), a_task("K03")]
        root = sample_project(tasks)
        steps: Dict[str, List[Dict[str, JsonValue]]] = {task.id: [SLOW] for task in tasks}
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        run = TicketRun(root, TICKET, console=a_console(), adapter=adapter, limit=a_limit(2))

        asyncio.run(run.execute())

        assert self._most_at_once(adapter) == 2

    def test_the_default_limit_is_eight_agents_at_once(self) -> None:
        """Proves the parity row of ``TKT-4``."""
        gate = LimitGate(MachineMeter(cpu_reader=lambda: 10.0, memory_reader=lambda: (100, 1000)))

        assert gate.may_start(7)
        assert not gate.may_start(8)

    @pytest.mark.parametrize(
        ("tasks", "refusal"),
        [
            ([a_task("K01", files=["src/a.py"]), a_task("K02", files=["src/a.py"])], SEGraphFileShared),
            ([a_task("K01", agent="implementer")], SEGraphTestsMissing),
        ],
        ids=["one-file-for-two-tasks-of-a-wave", "code-with-no-tests-first"],
    )
    def test_a_plan_that_cannot_run_in_parallel_tests_first_is_refused(
        self, tmp_path: Path, tasks: List[PlanTask], refusal: Type[Exception]
    ) -> None:
        """Proves the parity row of ``TKT-4``."""
        with pytest.raises(refusal):
            TicketPlanFile(tmp_path / "docs" / "tickets" / TICKET).write("Sample", tasks)

    def test_tests_that_do_not_load_are_sent_back_before_they_are_integrated(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-4``."""
        tasks = [a_task("K01", agent="test-writer", files=["tests/test_new.py"])]
        root = sample_project(tasks)
        passing = "def test_new() -> None:\n    assert True\n"
        broken = "import a_module_nobody_pinned\n" + passing
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "K01": [{"write": {"tests/test_new.py": broken}}, {"write": {"tests/test_new.py": passing}}]
        }
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        recorder = JournalRecorder(root / ".git", TICKET)
        recorder.begin(["tests/test_new.py"], [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        load = TicketTestLoad(a_config(["python"]), StandInPackSet((sys.executable, "-m", "pytest")))
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        wave = TicketWave(root, TICKET, tasks, adapter, recorder, integration, progress, load, a_limit())

        asyncio.run(wave.complete(tasks))

        assert len(self._started(adapter)) == 2
        assert (root / "tests" / "test_new.py").read_text(encoding="utf-8") == passing

    def test_a_run_after_a_stop_skips_the_integrated_tasks(self, sample_project: ProjectMaker, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-11``."""
        root = sample_project(self._chain())
        self._stopped_in_wave_two(root, tmp_path / "first")
        adapter, run = a_ticket_run(root, tmp_path / "second", self._chain())

        asyncio.run(run.execute())

        assert self._started(adapter) == ["K02"]
        assert set(self._states(root).values()) == {"integrated"}

    def test_a_task_changed_since_its_integration_runs_again(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-11``."""
        root = sample_project(self._chain())
        self._stopped_in_wave_two(root, tmp_path / "first")
        changed = [a_task("K01", files=["src/k01.py", "src/k01_more.py"]), a_task("K02", depends_on=["K01"])]
        self._approve_again(root, changed)
        adapter, run = a_ticket_run(root, tmp_path / "second", changed)

        asyncio.run(run.execute())

        assert self._started(adapter) == ["K01", "K02"]

    def test_a_reworded_title_does_not_run_an_integrated_task_again(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``TKT-11``."""
        root = sample_project(self._chain())
        self._stopped_in_wave_two(root, tmp_path / "first")
        first, second = self._chain()
        reworded = [first.model_copy(update={"title": "The same work, reworded"}), second]
        self._approve_again(root, reworded)
        adapter, run = a_ticket_run(root, tmp_path / "second", reworded)

        asyncio.run(run.execute())

        assert self._started(adapter) == ["K02"]

    def test_an_approved_plan_runs_to_the_person_s_code_review_with_nothing_committed(
        self, sample_project: ProjectMaker, tmp_path: Path
    ) -> None:
        """Proves the parity row of ``.claude/workflows/ticket-run.js``."""
        tasks = [
            a_task("K01", agent="test-writer", files=["tests/test_new.py"]),
            a_task("K02", agent="implementer", depends_on=["K01"], files=["src/new.py"]),
        ]
        root = sample_project(tasks)
        head = git(root, "rev-parse", "HEAD")
        adapter, run = a_ticket_run(root, tmp_path / "stand-in", tasks)

        asyncio.run(run.execute())

        assert run.exit_code == ExitCode.SUCCESS
        assert [line["agent"] for line in adapter.runs() if line["event"] == "start"] == [
            "test-writer",
            "implementer",
            "reviewer",
            "explainer",
        ]
        assert (root / "src" / "new.py").is_file()
        assert git(root, "rev-parse", "HEAD") == head
        assert git(root, "diff", "--cached", "--name-only") == ""
        plan = TicketPlanFile(root / "docs" / "tickets" / TICKET)
        assert "Awaiting code review" in plan.path.read_text(encoding="utf-8")
        assert len(worktrees(root)) == 1
