from __future__ import annotations

# Standard library imports
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.claim.claim import TicketClaims
from hscaffold.module.ticket.run.exception import (
    SETicketRunPlanChangeNeeded,
    SETicketRunRebuildNeeded,
    SETicketRunTaskFailed,
)
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.claim.scripted_check import ScriptedClaimCheck
from tests.module.ticket.run.helpers import TICKET, a_config, a_limit, a_task, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter

TEST_FILE = "tests/test_k01.py"
FAILED: Dict[str, JsonValue] = {"answer": {"status": "failed", "problem": "the build broke"}}
Steps = Dict[str, List[Dict[str, JsonValue]]]


class TestTicketWaveClaim:
    def _build(
        self, root: Path, tmp_path: Path, tasks: List[PlanTask], steps: Optional[Steps] = None
    ) -> Tuple[
        TicketWave,
        StandInWorkerAdapter,
        JournalRecorder,
        TicketProgressFile,
        ScriptedClaimCheck,
        TicketIntegration,
    ]:
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        load = TicketTestLoad(a_config())
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        check = ScriptedClaimCheck()
        claims = TicketClaims(root, TICKET, tasks, integration, load, check=check, areas=["src/"])
        wave = TicketWave(root, TICKET, tasks, adapter, recorder, integration, progress, load, a_limit(), claims=claims)
        return wave, adapter, recorder, progress, check, integration

    def _chain(self) -> List[PlanTask]:
        return [
            a_task("K01", agent="test-writer", files=[TEST_FILE]),
            a_task("K02", agent="implementer", depends_on=["K01"]),
        ]

    def _blocked(self, entry: str, *entries: str) -> Dict[str, JsonValue]:
        return {"answer": {"status": "blocked", "blocked-by": [entry, *entries]}}

    def _complete(self, wave: TicketWave, *waves: List[PlanTask]) -> None:
        for tasks in waves:
            asyncio.run(wave.complete(tasks))

    def _states(self, recorder: JournalRecorder) -> Dict[str, JournalTaskState]:
        journal = recorder.journal()
        assert journal is not None
        return {task.id: task.state for task in journal.tasks}

    def _prompts(self, adapter: StandInWorkerAdapter, task_id: str) -> List[str]:
        return [request.prompt for request in adapter.requests if f"Task: {task_id}" in request.prompt]

    def _own_files(self, recorder: JournalRecorder) -> List[str]:
        journal = recorder.journal()
        assert journal is not None
        return list(journal.own_files)

    def _starts(self, adapter: StandInWorkerAdapter) -> List[JsonValue]:
        return [line["task"] for line in adapter.runs() if line["event"] == "start"]

    def test_a_test_that_fails_on_the_tree_goes_to_its_writer_then_the_blocked_task_is_retried(
        self, tmp_path: Path
    ) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._chain()
        steps: Steps = {
            "K01": [{"write": {TEST_FILE: "fails\n"}}, {"write": {TEST_FILE: "# fixed\n"}}],
            "K02": [self._blocked(f"{TEST_FILE}: fix the assertion")],
        }
        wave, adapter, recorder, progress, check, _ = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1], tasks[1:])

        assert len(self._prompts(adapter, "K01")) == 2
        assert len(self._prompts(adapter, "K02")) == 2
        assert check.targets() == [TEST_FILE]
        assert (root / TEST_FILE).read_text(encoding="utf-8") == "# fixed\n"
        assert set(self._states(recorder).values()) == {JournalTaskState.INTEGRATED}
        assert any(f"K01 fixed {TEST_FILE} for K02" in event for event in progress.events())
        assert any(f"K02 claimed {TEST_FILE}: proved-on-tree, fix" in event for event in progress.events())

    def test_a_test_that_passes_on_the_tree_and_fails_with_the_change_is_proved(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02", agent="implementer", depends_on=["K01"])]
        steps: Steps = {
            "K02": [
                {
                    "write": {"src/k02.py": "fails\n"},
                    "answer": {"status": "blocked", "blocked-by": ["src/k01.py: src/k02.py::test_one must pass"]},
                }
            ],
        }
        wave, adapter, recorder, progress, check, _ = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1], tasks[1:])

        assert check.targets() == ["src/k02.py::test_one", "src/k02.py::test_one"]
        assert len(self._prompts(adapter, "K01")) == 2
        assert any("K02 claimed src/k01.py: proved-with-change, fix" in event for event in progress.events())
        assert set(self._states(recorder).values()) == {JournalTaskState.INTEGRATED}

    def test_a_test_that_passes_both_ways_sends_the_claim_back_and_no_file_changes_hands(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._chain()
        steps: Steps = {
            "K02": [
                {
                    "write": {"src/k02.py": "# first\n"},
                    "answer": {"status": "blocked", "blocked-by": [f"{TEST_FILE}: the assertion is wrong"]},
                }
            ],
        }
        wave, adapter, recorder, progress, _, integration = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1], tasks[1:])

        retry = self._prompts(adapter, "K02")[1]
        assert f"Your claim on {TEST_FILE} was not proved" in retry
        assert f"{TEST_FILE} passed" in retry
        assert len(self._prompts(adapter, "K01")) == 1
        assert TEST_FILE not in integration.ownership["K02"]
        assert not any(" fixed " in event for event in progress.events())
        assert self._states(recorder)["K02"] == JournalTaskState.INTEGRATED

    def test_a_claim_naming_a_whole_suite_runs_only_the_one_target_its_file_maps_to(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._chain()
        steps: Steps = {"K02": [self._blocked(f"{TEST_FILE}: run the whole suite with uv run pytest tests/")]}
        wave, _, _, _, check, _ = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1], tasks[1:])

        assert check.targets() == [TEST_FILE]

    def test_one_claim_is_run_once_in_one_round(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._chain()
        steps: Steps = {
            "K01": [{"write": {TEST_FILE: "fails\n"}}, {"write": {TEST_FILE: "# fixed\n"}}],
            "K02": [self._blocked(f"{TEST_FILE}: fix one thing", f"{TEST_FILE}: fix another")],
        }
        wave, _, _, _, check, _ = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1], tasks[1:])

        assert check.targets() == [TEST_FILE]

    def test_a_proved_file_no_task_owns_is_given_to_the_blocked_task_and_recorded_as_the_ticket_s(
        self, tmp_path: Path
    ) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._chain()
        steps: Steps = {
            "K01": [{"write": {TEST_FILE: "fails\n"}}],
            "K02": [
                self._blocked("src/helper.py: add a function"),
                {"write": {"src/k02.py": "# K02\n", "src/helper.py": "# helper\n"}},
            ],
        }
        wave, adapter, recorder, progress, _, integration = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1], tasks[1:])

        assert TicketWave.GIVEN_INSTRUCTION.format(path="src/helper.py") in self._prompts(adapter, "K02")[1]
        assert "src/helper.py" in self._own_files(recorder)
        assert "src/helper.py" in integration.ownership["K02"]
        assert (root / "src" / "helper.py").read_text(encoding="utf-8") == "# helper\n"
        given = TicketIntegration.GIVEN_EVENT.format(path="src/helper.py", task="K02")
        assert any(given in event for event in progress.events())
        assert self._states(recorder)["K02"] == JournalTaskState.INTEGRATED

    def test_a_file_no_task_owns_changed_on_the_development_branch_stops_the_run_for_a_rebuild(
        self, tmp_path: Path
    ) -> None:
        root = SampleRepository().create(tmp_path)
        git(root, "checkout", "-q", "-B", "feature/tickets")
        git(root, "checkout", "-q", "-B", "develop")
        (root / "src" / "app.py").write_text("print('fixed on develop')\n", encoding="utf-8")
        subprocess.run(["git", "commit", "-q", "-am", "Fix app"], cwd=root, check=True, capture_output=True)
        git(root, "checkout", "-q", "feature/tickets")
        tasks = [a_task("K01"), a_task("K02")]
        steps: Steps = {"K02": [self._blocked("src/app.py: fix the print")]}
        wave, adapter, recorder, _, check, integration = self._build(root, tmp_path, tasks, steps)

        with pytest.raises(SETicketRunRebuildNeeded) as raised:
            self._complete(wave, tasks)

        assert raised.value.action == TicketWave.REBUILD_ACTION
        assert "src/app.py" in raised.value.cause
        assert check.runs == []
        assert "src/app.py" not in self._own_files(recorder)
        assert "src/app.py" not in integration.ownership["K02"]
        assert len(self._prompts(adapter, "K02")) == 1
        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED

    def test_a_source_file_a_test_writer_proves_goes_to_the_coding_task_that_depends_on_it(
        self, tmp_path: Path
    ) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._chain()
        steps: Steps = {
            "K01": [
                {
                    "write": {TEST_FILE: "fails\n"},
                    "answer": {"status": "blocked", "blocked-by": [f"src/helper.py: {TEST_FILE}::test_one fails"]},
                }
            ],
        }
        wave, adapter, recorder, _, _, integration = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1])

        handed = TicketWave.HANDED_INSTRUCTION.format(path="src/helper.py", owner="K02")
        assert handed in self._prompts(adapter, "K01")[1]
        assert "src/helper.py" in integration.ownership["K02"]
        assert "src/helper.py" not in integration.ownership["K01"]
        assert "src/helper.py" in self._own_files(recorder)
        assert self._states(recorder)["K01"] == JournalTaskState.INTEGRATED

    def test_a_source_file_a_test_writer_proves_with_no_coding_task_stops_the_run_for_a_plan_change(
        self, tmp_path: Path
    ) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = self._chain()[:1]
        steps: Steps = {
            "K01": [
                {
                    "write": {TEST_FILE: "fails\n"},
                    "answer": {"status": "blocked", "blocked-by": [f"src/helper.py: {TEST_FILE}::test_one fails"]},
                }
            ],
        }
        wave, adapter, recorder, _, _, _ = self._build(root, tmp_path, tasks, steps)

        with pytest.raises(SETicketRunPlanChangeNeeded) as raised:
            self._complete(wave, tasks)

        assert raised.value.action == TicketWave.PLAN_ACTION
        assert "src/helper.py" in raised.value.cause
        assert "src/helper.py" not in self._own_files(recorder)
        assert len(self._prompts(adapter, "K01")) == 1

    def test_a_blocked_task_waits_until_the_owner_of_its_wave_is_integrated(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        steps: Steps = {"K01": [FAILED], "K02": [self._blocked("src/k01.py: add a function")]}
        wave, adapter, recorder, progress, _, _ = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks)

        assert self._starts(adapter)[2:] == ["K01", "K01", "K02"]
        assert len(self._prompts(adapter, "K02")) == 2
        assert set(self._states(recorder).values()) == {JournalTaskState.INTEGRATED}
        assert any("K01 fixed src/k01.py for K02" in event for event in progress.events())

    def test_a_blocked_task_whose_owner_stopped_stops_with_the_file_named(self, tmp_path: Path) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02")]
        steps: Steps = {"K01": [FAILED, FAILED], "K02": [self._blocked("src/k01.py: add a function")]}
        wave, adapter, _, _, _, _ = self._build(root, tmp_path, tasks, steps)

        with pytest.raises(SETicketRunTaskFailed) as raised:
            self._complete(wave, tasks)

        assert "src/k01.py" in raised.value.cause
        assert "which no integrated task owns" in raised.value.cause
        assert len(self._prompts(adapter, "K02")) == 1

    @pytest.mark.parametrize("file", ["src/k02.py", "src/extra.py"], ids=["own-file", "listed-file"])
    def test_a_claim_on_a_file_of_the_task_runs_no_check(self, tmp_path: Path, file: str) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K02", agent="implementer", files=["src/k02.py", "src/extra.py"])]
        steps: Steps = {"K02": [self._blocked(f"{file}: add a function")]}
        wave, adapter, recorder, progress, check, _ = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks)

        assert check.runs == []
        assert not any(" claimed " in event for event in progress.events())
        entries = f"{file}: add a function"
        assert TicketWave.FIXED_INSTRUCTION.format(entries=entries) in self._prompts(adapter, "K02")[1]
        assert self._states(recorder)["K02"] == JournalTaskState.INTEGRATED

    def test_a_change_to_an_earlier_task_s_file_reaches_its_owner_and_the_handing_task_runs_once(
        self, tmp_path: Path
    ) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02", agent="implementer", depends_on=["K01"])]
        steps: Steps = {
            "K01": [{"write": {"src/k01.py": "# K01\n"}}, {"write": {"src/k01.py": "# K01 merged\n"}}],
            "K02": [{"write": {"src/k02.py": "# K02\n", "src/k01.py": "# changed by K02\n"}}],
        }
        wave, adapter, recorder, progress, _, _ = self._build(root, tmp_path, tasks, steps)

        self._complete(wave, tasks[:1], tasks[1:])

        forwarded = self._prompts(adapter, "K01")[1]
        assert "Task K02 changed src/k01.py, a file of yours" in forwarded
        assert "+# changed by K02" in forwarded
        assert len(self._prompts(adapter, "K02")) == 1
        assert (root / "src" / "k01.py").read_text(encoding="utf-8") == "# K01 merged\n"
        assert (root / "src" / "k02.py").read_text(encoding="utf-8") == "# K02\n"
        assert set(self._states(recorder).values()) == {JournalTaskState.INTEGRATED}
        assert any("K01 fixed src/k01.py for K02" in event for event in progress.events())

    def test_a_forwarded_change_its_owner_cannot_make_stops_the_run_under_the_handing_task(
        self, tmp_path: Path
    ) -> None:
        root = SampleRepository().create(tmp_path)
        tasks = [a_task("K01"), a_task("K02", agent="implementer", depends_on=["K01"])]
        steps: Steps = {
            "K01": [{"write": {"src/k01.py": "# K01\n"}}, FAILED],
            "K02": [{"write": {"src/k02.py": "# K02\n", "src/k01.py": "# changed by K02\n"}}],
        }
        wave, _, _, _, _, _ = self._build(root, tmp_path, tasks, steps)

        with pytest.raises(SETicketRunTaskFailed) as raised:
            self._complete(wave, tasks[:1], tasks[1:])

        assert raised.value.cause.startswith("K02:")
