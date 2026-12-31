from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import a_config, a_limit, a_task
from tests.module.ticket.run.wave.credit.share.limited_tool import StandInLimitedTool


class TestWaveSession:
    def _session(
        self, tmp_path: Path, ticket: str, count: int, budget: int
    ) -> Tuple[TicketWave, StandInLimitedTool, JournalRecorder]:
        tasks = [a_task(f"K0{number}") for number in range(1, count + 1)]
        root = SampleRepository().create(tmp_path / ticket / "checkout")
        policy = CreditPolicy.model_validate({"budgets": {"stand-in": {"requests-per-minute": budget}}})
        credit = CreditCheck(policy, folder=tmp_path / "credits", poll_interval_s=0.01)
        adapter = StandInLimitedTool(
            tmp_path / ticket / "stand-in",
            root,
            tasks,
            tmp_path / "gauge",
            budget,
            check=CreditCheck(policy, folder=tmp_path / "credits"),
            steps={task.id: [{"sleep-s": 0.5}] for task in tasks},
        )
        recorder = JournalRecorder(root / ".git", ticket)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / ticket)
        progress.create()
        integration = TicketIntegration(root, ticket, tasks, recorder, progress, adapter)
        wave = TicketWave(
            root,
            ticket,
            tasks,
            adapter,
            recorder,
            integration,
            progress,
            TicketTestLoad(a_config()),
            a_limit(),
            credit=credit,
        )
        return wave, adapter, recorder

    @pytest.mark.parametrize(("budget", "count"), [(1, 1), (2, 3)])
    def test_two_sessions_never_hold_more_shares_together_than_the_budget(
        self, tmp_path: Path, budget: int, count: int
    ) -> None:
        sessions = [self._session(tmp_path, ticket, count, budget) for ticket in ("T1.01", "T1.02")]

        asyncio.run(self._both([wave for wave, _, _ in sessions]))

        adapters = [adapter for _, adapter, _ in sessions]
        holders = [held for adapter in adapters for held in adapter.holders]
        assert len(holders) == 2 * count
        assert max(len(held) for held in holders) == budget
        assert [task for adapter in adapters for task in adapter.limited] == []
        for _, _, recorder in sessions:
            journal = recorder.journal()
            assert journal is not None
            assert {task.state for task in journal.tasks} == {JournalTaskState.INTEGRATED}
        assert CreditCheck(CreditPolicy(), folder=tmp_path / "credits").shares("stand-in") == []

    async def _both(self, waves: List[TicketWave]) -> None:
        async with asyncio.timeout(60):
            await asyncio.gather(*[wave.complete(wave.tasks) for wave in waves])
