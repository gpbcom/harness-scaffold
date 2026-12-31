from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.handoff.exception.handoff_errors import SEHandoffMissingError
from hscaffold.engine.orchestrator.worktree.handoff.handoff import HandoffFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.ticket.run.refusal.refusal import HandoffRefusal
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunConflictUnresolved
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task, git
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTicketIntegration:
    def _tasks(self) -> List[PlanTask]:
        return [
            a_task("K01", files=["src/app.py"]),
            a_task("K02", files=["README.md"]),
            a_task("K03", files=["tests/test_app.py"]),
        ]

    def _wave(
        self,
        tmp_path: Path,
        steps: Optional[Dict[str, List[Dict[str, JsonValue]]]] = None,
        configured: bool = True,
    ) -> Tuple[Path, TicketIntegration, JournalRecorder, TicketProgressFile, StandInWorkerAdapter]:
        root = SampleRepository().create(tmp_path)
        tasks = self._tasks()
        recorder = JournalRecorder(root / ".git", TICKET)
        recorder.begin(
            ["src/app.py", "README.md", "tests/test_app.py"],
            [task.model_dump(mode="json", by_alias=True) for task in tasks],
        )
        progress_folder = tmp_path / "progress"
        progress_folder.mkdir()
        progress = TicketProgressFile(progress_folder)
        progress.create()
        adapter = StandInWorkerAdapter(tmp_path / "stand-in", root, tasks, steps)
        if steps is None:
            integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        else:
            credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
            integration = TicketIntegration(
                root,
                TICKET,
                tasks,
                recorder,
                progress,
                adapter,
                config=a_config() if configured else None,
                journal=CallJournal(root),
                throttle=MachineThrottle(None, str(root), credit=credit, folder=tmp_path / "throttle"),
                credit=credit,
            )
        return root, integration, recorder, progress, adapter

    def _hand_off(
        self,
        root: Path,
        recorder: JournalRecorder,
        task_id: str,
        changes: Dict[str, str],
        status: HandoffStatus = HandoffStatus.DONE,
    ) -> None:
        folder = WorktreeFolder(root, TICKET)
        worktree = asyncio.run(folder.create(task_id))
        for name, text in changes.items():
            target = worktree.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")
        blocked_by = ["src/other.py"] if status == HandoffStatus.BLOCKED else None
        handoff = asyncio.run(HandoffFile(root, TICKET).save(worktree, status, blocked_by=blocked_by))
        asyncio.run(folder.remove(worktree))
        recorder.task_started(task_id)
        if status == HandoffStatus.BLOCKED:
            recorder.task_ended(task_id, JournalTaskState.BLOCKED)
        else:
            recorder.task_ended(task_id, JournalTaskState.HANDED_OFF, handoff.patch)

    def _state(self, recorder: JournalRecorder, task_id: str) -> JournalTaskState:
        journal = recorder.journal()
        assert journal is not None
        return next(task.state for task in journal.tasks if task.id == task_id)

    def _pending(self, root: Path, task_id: str) -> bool:
        return asyncio.run(HandoffFile(root, TICKET).patch_path(task_id)).exists()

    def test_two_hand_offs_end_in_the_working_tree_without_a_stage_or_a_commit(self, tmp_path: Path) -> None:
        root, integration, _, _, _ = self._wave(tmp_path)
        recorder = JournalRecorder(root / ".git", TICKET)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        self._hand_off(root, recorder, "K02", {"README.md": "# Changed\n"})
        head = git(root, "rev-parse", "HEAD")
        refused = asyncio.run(integration.integrate(["K01", "K02"]))
        assert refused == []
        assert (root / "src/app.py").read_text(encoding="utf-8") == "VALUE = 1\n"
        assert (root / "README.md").read_text(encoding="utf-8") == "# Changed\n"
        assert git(root, "diff", "--cached", "--name-only") == ""
        assert git(root, "rev-parse", "HEAD") == head

    def test_integrated_tasks_are_recorded_and_their_pending_files_are_gone(self, tmp_path: Path) -> None:
        root, integration, recorder, _, _ = self._wave(tmp_path)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        self._hand_off(root, recorder, "K02", {"README.md": "# Changed\n"})
        asyncio.run(integration.integrate(["K01", "K02"]))
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED
        assert self._state(recorder, "K02") == JournalTaskState.INTEGRATED
        assert not self._pending(root, "K01")
        assert not self._pending(root, "K02")

    @pytest.mark.parametrize(
        ("path", "text"),
        [("docs/elsewhere.md", "Nobody owns this.\n")],
        ids=["a-file-of-no-task"],
    )
    def test_a_patch_outside_its_task_is_refused_and_the_next_one_goes_on(
        self, tmp_path: Path, path: str, text: str
    ) -> None:
        root, integration, recorder, _, _ = self._wave(tmp_path)
        self._hand_off(root, recorder, "K01", {path: text})
        self._hand_off(root, recorder, "K03", {"tests/test_app.py": "X = 3\n"})
        refused = asyncio.run(integration.integrate(["K01", "K03"]))
        assert refused == [HandoffRefusal(task="K01", files=[path])]
        assert not (root / path).exists()
        assert self._state(recorder, "K01") == JournalTaskState.HANDED_OFF
        assert self._state(recorder, "K03") == JournalTaskState.INTEGRATED
        assert not self._pending(root, "K01")
        assert (root / "tests/test_app.py").read_text(encoding="utf-8") == "X = 3\n"

    def test_a_new_file_beside_an_owned_file_is_appended_and_logged(self, tmp_path: Path) -> None:
        root, integration, recorder, progress, _ = self._wave(tmp_path)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n", "src/extra.py": "EXTRA = 1\n"})
        refused = asyncio.run(integration.integrate(["K01"]))
        assert refused == []
        assert (root / "src/extra.py").read_text(encoding="utf-8") == "EXTRA = 1\n"
        journal = recorder.journal()
        assert journal is not None
        assert "src/extra.py" in journal.own_files
        assert "src/extra.py" in integration.ownership["K01"]
        assert TicketIntegration.APPENDED_EVENT.format(task="K01", path="src/extra.py") in progress.events()

    def test_a_blocked_task_is_applied_and_stays_blocked(self, tmp_path: Path) -> None:
        root, integration, recorder, _, _ = self._wave(tmp_path)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"}, HandoffStatus.BLOCKED)
        refused = asyncio.run(integration.integrate(["K01"]))
        assert refused == []
        assert (root / "src/app.py").read_text(encoding="utf-8") == "VALUE = 1\n"
        assert self._state(recorder, "K01") == JournalTaskState.BLOCKED

    def test_a_conflict_runs_the_integrator_then_records_the_task_and_the_ones_after_it(self, tmp_path: Path) -> None:
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "integrator": [{"write": {"src/app.py": "merged\n"}, "answer": {"status": "done"}}]
        }
        root, integration, recorder, progress, adapter = self._wave(tmp_path, steps)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        self._hand_off(root, recorder, "K02", {"README.md": "# Changed\n"})
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        head = git(root, "rev-parse", "HEAD")
        refused = asyncio.run(integration.integrate(["K01", "K02"]))
        assert refused == []
        assert [line["event"] for line in adapter.runs()] == ["start", "end"]
        assert (root / "src/app.py").read_text(encoding="utf-8") == "merged\n"
        assert (root / "README.md").read_text(encoding="utf-8") == "# Changed\n"
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED
        assert self._state(recorder, "K02") == JournalTaskState.INTEGRATED
        assert git(root, "rev-parse", "HEAD") == head
        assert TicketIntegration.CONFLICT_EVENT.format(task="K01", paths="src/app.py") in progress.events()

    def test_a_partial_conflict_keeps_the_other_files_of_the_patch(self, tmp_path: Path) -> None:
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "integrator": [{"write": {"src/app.py": "merged\n"}, "answer": {"status": "done"}}]
        }
        root, integration, recorder, _, _ = self._wave(tmp_path, steps)
        integration.ownership["K01"].extend(["src/second.py", "src/[slug].py"])
        (root / "src/second.py").write_text("SECOND = 0\n", encoding="utf-8")
        (root / "src/[slug].py").write_text("SLUG = 0\n", encoding="utf-8")
        git(root, "add", "src/second.py", "src/[slug].py")
        git(root, "commit", "-q", "-m", "Add second")
        self._hand_off(
            root,
            recorder,
            "K01",
            {
                "src/app.py": "VALUE = 1\n",
                "src/second.py": "SECOND = 1\n",
                "src/extra.py": "EXTRA = 1\n",
                "src/[slug].py": "SLUG = 1\n",
                "src/[id].py": "ID = 1\n",
            },
        )
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        refused = asyncio.run(integration.integrate(["K01"]))
        assert refused == []
        assert (root / "src/app.py").read_text(encoding="utf-8") == "merged\n"
        assert (root / "src/second.py").read_text(encoding="utf-8") == "SECOND = 1\n"
        assert (root / "src/extra.py").read_text(encoding="utf-8") == "EXTRA = 1\n"
        assert (root / "src/[slug].py").read_text(encoding="utf-8") == "SLUG = 1\n"
        assert (root / "src/[id].py").read_text(encoding="utf-8") == "ID = 1\n"
        assert git(root, "diff", "--cached", "--name-only") == ""
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED
        assert not self._pending(root, "K01")

    def test_the_integrator_is_one_call_of_its_kind_for_the_task_in_the_main_checkout(self, tmp_path: Path) -> None:
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "integrator": [{"write": {"src/app.py": "merged\n"}, "answer": {"status": "done"}}]
        }
        root, integration, recorder, _, adapter = self._wave(tmp_path, steps)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        asyncio.run(integration.integrate(["K01"]))
        assert [(request.agent_kind, request.task_id) for request in adapter.requests] == [
            (AgentKind.INTEGRATOR, "K01")
        ]
        assert Path(adapter.requests[0].worktree) == root
        assert [Path(str(line["folder"])) for line in adapter.runs()] == [root, root]
        assert git(root, "diff", "--cached", "--name-only") == ""

    def test_a_resolved_conflict_adds_one_line_of_the_integrator_to_the_journal_of_calls(self, tmp_path: Path) -> None:
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "integrator": [{"write": {"src/app.py": "merged\n"}, "answer": {"status": "done"}}]
        }
        root, integration, recorder, _, _ = self._wave(tmp_path, steps)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        asyncio.run(integration.integrate(["K01"]))
        records = CallJournal(root).read()
        assert [(record.kind, record.task, record.ticket) for record in records] == [
            (AgentKind.INTEGRATOR, "K01", TICKET)
        ]

    @pytest.mark.parametrize(
        ("steps_of_integrator", "starts"),
        [
            ([{"answer": {"status": "failed", "problem": "Cannot merge."}}] * 2, 2),
            ([{"write": {"src/app.py": "half\n"}, "answer": {"status": "blocked"}}] * 2, 2),
            ([{"write": {"src/app.py": "merged\n"}, "answer": {"status": "done"}, "commit": True}], 1),
        ],
        ids=["the-integrator-fails", "the-integrator-ends-blocked", "the-integrator-commits"],
    )
    def test_an_integrator_that_does_not_resolve_raises_and_keeps_the_earlier_tasks(
        self, tmp_path: Path, steps_of_integrator: List[Dict[str, JsonValue]], starts: int
    ) -> None:
        root, integration, recorder, _, adapter = self._wave(tmp_path, {"integrator": steps_of_integrator})
        self._hand_off(root, recorder, "K02", {"README.md": "# Changed\n"})
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        with pytest.raises(SETicketRunConflictUnresolved) as error:
            asyncio.run(integration.integrate(["K02", "K01"]))
        assert error.value.cause == "The integrator did not resolve the conflict of K01 on src/app.py."
        assert error.value.action == "Resolve the conflict by hand, then run the ticket again."
        assert [line["event"] for line in adapter.runs()].count("start") == starts
        assert self._state(recorder, "K02") == JournalTaskState.INTEGRATED
        assert self._state(recorder, "K01") == JournalTaskState.HANDED_OFF
        assert self._pending(root, "K01")
        assert (root / "README.md").read_text(encoding="utf-8") == "# Changed\n"

    def test_without_a_config_the_harness_yaml_of_the_root_is_read_for_the_integrator(self, tmp_path: Path) -> None:
        steps: Dict[str, List[Dict[str, JsonValue]]] = {
            "integrator": [{"write": {"src/app.py": "merged\n"}, "answer": {"status": "done"}}]
        }
        root, integration, recorder, _, _ = self._wave(tmp_path, steps, configured=False)
        HarnessConfigFile().write(a_config(), root / TicketIntegration.CONFIG_FILE)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        assert asyncio.run(integration.integrate(["K01"])) == []
        assert (root / "src/app.py").read_text(encoding="utf-8") == "merged\n"
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED

    @pytest.mark.parametrize("content", [None, "project: 3\n"], ids=["a-missing-file", "an-invalid-file"])
    def test_without_a_usable_harness_yaml_a_conflict_is_unresolved_and_no_agent_runs(
        self, tmp_path: Path, content: Optional[str]
    ) -> None:
        root, integration, recorder, _, adapter = self._wave(tmp_path, {}, configured=False)
        if content is not None:
            (root / "harness.yaml").write_text(content, encoding="utf-8")
        self._hand_off(root, recorder, "K02", {"README.md": "# Changed\n"})
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        (root / "src/app.py").write_text("VALUE = 2\n", encoding="utf-8")
        with pytest.raises(SETicketRunConflictUnresolved):
            asyncio.run(integration.integrate(["K02", "K01"]))
        assert adapter.runs() == []
        assert self._state(recorder, "K02") == JournalTaskState.INTEGRATED
        assert self._state(recorder, "K01") == JournalTaskState.HANDED_OFF
        assert (root / "src/app.py").read_text(encoding="utf-8") == "VALUE = 2\n"

    def test_without_a_conflict_an_invalid_harness_yaml_is_never_read(self, tmp_path: Path) -> None:
        root, integration, recorder, _, _ = self._wave(tmp_path)
        (root / "harness.yaml").write_text("project: 3\n", encoding="utf-8")
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n"})
        assert asyncio.run(integration.integrate(["K01"])) == []
        assert self._state(recorder, "K01") == JournalTaskState.INTEGRATED

    def test_an_empty_list_does_nothing(self, tmp_path: Path) -> None:
        root, integration, recorder, progress, adapter = self._wave(tmp_path)
        before = git(root, "status", "--porcelain")
        assert asyncio.run(integration.integrate([])) == []
        assert git(root, "status", "--porcelain") == before
        assert adapter.runs() == []
        assert progress.events() == []
        assert self._state(recorder, "K01") == JournalTaskState.PENDING

    def test_a_hand_off_holding_a_code_graph_is_refused_even_when_its_task_owns_it(self, tmp_path: Path) -> None:
        graph = "src/a/.graphify/graph.svg"
        root, integration, recorder, progress, _ = self._wave(tmp_path)
        integration.ownership["K01"].append(graph)
        self._hand_off(root, recorder, "K01", {"src/app.py": "VALUE = 1\n", graph: "<svg></svg>\n"})
        refused = asyncio.run(integration.integrate(["K01"]))
        assert refused == [HandoffRefusal(task="K01", files=[graph])]
        assert not self._pending(root, "K01")
        assert not (root / graph).exists()
        assert not (root / "src/a/.graphify").exists()
        assert self._state(recorder, "K01") == JournalTaskState.HANDED_OFF
        assert TicketIntegration.GRAPH_EVENT.format(task="K01", paths=graph) in progress.events()

    def test_another_task_of_the_same_call_without_a_graph_is_integrated_as_before(self, tmp_path: Path) -> None:
        graph = "src/a/.graphify/graph.svg"
        root, integration, recorder, _, _ = self._wave(tmp_path)
        integration.ownership["K01"].append(graph)
        self._hand_off(root, recorder, "K01", {graph: "<svg></svg>\n"})
        self._hand_off(root, recorder, "K02", {"README.md": "# Changed\n"})
        refused = asyncio.run(integration.integrate(["K01", "K02"]))
        assert refused == [HandoffRefusal(task="K01", files=[graph])]
        assert (root / "README.md").read_text(encoding="utf-8") == "# Changed\n"
        assert self._state(recorder, "K02") == JournalTaskState.INTEGRATED
        assert not self._pending(root, "K02")
        assert not (root / graph).exists()

    def test_a_task_with_no_hand_off_is_passed_on_unchanged(self, tmp_path: Path) -> None:
        _, integration, recorder, progress, _ = self._wave(tmp_path)
        with pytest.raises(SEHandoffMissingError):
            asyncio.run(integration.integrate(["K01"]))
        assert self._state(recorder, "K01") == JournalTaskState.PENDING
        assert progress.events() == []
