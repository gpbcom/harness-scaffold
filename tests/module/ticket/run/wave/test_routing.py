from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_limit, a_task
from tests.module.ticket.run.tool.first import StandInFirstTool
from tests.module.ticket.run.tool.second import StandInSecondTool


class TestTicketWaveRouting:
    def _tasks(self) -> List[PlanTask]:
        return [a_task("K01", agent="implementer"), a_task("K02", agent="doc-writer")]

    def _build(
        self, tmp_path: Path, routes: Optional[Dict[str, str]]
    ) -> Tuple[TicketWave, StandInFirstTool, StandInSecondTool, JournalRecorder, List[PlanTask]]:
        tasks = self._tasks()
        root = SampleRepository().create(tmp_path / "checkout")
        first = StandInFirstTool(tmp_path / "first", root, tasks)
        second = StandInSecondTool(tmp_path / "second", root, tasks)
        routing: Optional[AgentRouting] = None
        if routes is not None:
            routing = StandInFirstTool.routing(first, second, routes)
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, first)
        wave = TicketWave(
            root,
            TICKET,
            tasks,
            first,
            recorder,
            integration,
            progress,
            TicketTestLoad(a_config()),
            a_limit(),
            routing=routing,
        )
        return wave, first, second, recorder, tasks

    def _tools(self, recorder: JournalRecorder) -> Dict[str, Optional[str]]:
        journal = recorder.journal()
        assert journal is not None
        return {task.id: task.tool for task in journal.tasks}

    @pytest.mark.parametrize(
        ("routes", "first_tasks", "second_tasks", "tools"),
        [
            ({"doc-writer": "codex"}, ["K01"], ["K02"], {"K01": "claude-code", "K02": "codex"}),
            ({"implementer": "codex"}, ["K02"], ["K01"], {"K01": "codex", "K02": "claude-code"}),
        ],
    )
    def test_each_worker_runs_on_the_tool_of_its_kind_and_the_journal_records_it(
        self,
        tmp_path: Path,
        routes: Dict[str, str],
        first_tasks: List[str],
        second_tasks: List[str],
        tools: Dict[str, str],
    ) -> None:
        wave, first, second, recorder, tasks = self._build(tmp_path, routes)

        asyncio.run(wave.complete(tasks))

        assert [task_id for task_id, _ in first.served()] == first_tasks
        assert [task_id for task_id, _ in second.served()] == second_tasks
        assert self._tools(recorder) == tools

    def test_with_no_routing_every_worker_runs_on_the_adapter_and_no_tool_is_recorded(self, tmp_path: Path) -> None:
        wave, first, second, recorder, tasks = self._build(tmp_path, None)

        asyncio.run(wave.complete(tasks))

        assert wave.routing is None
        assert sorted(task_id for task_id, _ in first.served()) == ["K01", "K02"]
        assert second.served() == []
        assert self._tools(recorder) == {"K01": None, "K02": None}
