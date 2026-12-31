from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Tuple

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


class TestWaveLimit:
    LIMIT = 2
    TICKETS = ("T1.01", "T1.02")

    def _ticket(self, tmp_path: Path, ticket: str, policy: CreditPolicy) -> Tuple[TicketWave, StandInLimitedTool]:
        tasks = [a_task("K01"), a_task("K02")]
        root = SampleRepository().create(tmp_path / ticket / "checkout")
        adapter = StandInLimitedTool(
            tmp_path / ticket / "stand-in",
            root,
            tasks,
            tmp_path / "gauge",
            self.LIMIT,
            steps={task.id: [{"sleep-s": 1.5}] for task in tasks},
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
            credit=CreditCheck(policy, folder=tmp_path / "credits", poll_interval_s=0.01),
        )
        return wave, adapter

    def _run(self, tmp_path: Path, policy: CreditPolicy) -> Tuple[List[TicketWave], List[StandInLimitedTool]]:
        built = [self._ticket(tmp_path, ticket, policy) for ticket in self.TICKETS]
        waves = [wave for wave, _ in built]
        asyncio.run(self._both(waves))
        return waves, [adapter for _, adapter in built]

    def test_two_tickets_within_the_budget_of_a_limited_provider_meet_no_rate_limit(self, tmp_path: Path) -> None:
        policy = CreditPolicy.model_validate({"budgets": {"stand-in": {"requests-per-minute": self.LIMIT}}})

        waves, adapters = self._run(tmp_path, policy)

        assert sum(len(adapter.requests) for adapter in adapters) == 4
        assert [task for adapter in adapters for task in adapter.limited] == []
        for wave in waves:
            journal = wave.recorder.journal()
            assert journal is not None
            assert {task.state for task in journal.tasks} == {JournalTaskState.INTEGRATED}

    def test_the_stand_in_answers_with_a_rate_limit_when_no_budget_holds_the_agents(self, tmp_path: Path) -> None:
        _, adapters = self._run(tmp_path, CreditPolicy())

        assert [task for adapter in adapters for task in adapter.limited]

    async def _both(self, waves: List[TicketWave]) -> None:
        async with asyncio.timeout(60):
            await asyncio.gather(*[wave.complete(wave.tasks) for wave in waves])
