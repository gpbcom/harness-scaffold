from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.sandbox.sandbox import SandboxPolicyReader
from hscaffold.module.ticket.run.worker.worker import TaskWorker
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task
from tests.module.ticket.run.stand_in_worker import StandInWorkerAdapter


class TestTaskWorkerSandbox:
    def _load(self) -> TicketTestLoad:
        class FixedLoad(TicketTestLoad):
            async def check(self, folder: Path, task: PlanTask) -> str:
                return ""

        return FixedLoad(a_config())

    def _worker(self, root: Path, reader: SandboxPolicyReader) -> TaskWorker:
        task = a_task("K01", files=["src/new.py"])
        adapter = StandInWorkerAdapter(WorktreeFolder(root, TICKET).path, root, [task])
        return TaskWorker(root, TICKET, task, adapter, self._load(), "", sandbox=reader)

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path / "checkout")

    def test_the_request_of_the_worker_carries_the_policy_of_its_reader(self, root: Path, tmp_path: Path) -> None:
        project = tmp_path / "policy"
        project.mkdir()
        config = HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": [],
                "git": {"host": "plain", "site": "https://git.example.com"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
                "modules": {"tickets": True},
                "orchestrator": {"sandbox": "required"},
            }
        )
        HarnessConfigFile().write(config, project / "harness.yaml")
        worker = self._worker(root, SandboxPolicyReader(project))

        asyncio.run(worker.execute())

        assert worker.request is not None
        assert worker.request.sandbox == SandboxPolicy(hosts=["git.example.com"], required=True)

    def test_a_sandbox_policy_that_cannot_be_read_becomes_the_problem_of_the_task(
        self, root: Path, tmp_path: Path
    ) -> None:
        project = tmp_path / "policy"
        project.mkdir()
        (project / "harness.yaml").write_text("project: [unclosed\n", encoding="utf-8")
        worker = self._worker(root, SandboxPolicyReader(project))

        asyncio.run(worker.execute())

        assert worker.problem != ""
        assert worker.handoff is None
