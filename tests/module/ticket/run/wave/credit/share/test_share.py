from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.run.exception import SETicketRunTaskFailed
from hscaffold.module.ticket.run.integration.integration import TicketIntegration
from hscaffold.module.ticket.run.load.load import TicketTestLoad
from hscaffold.module.ticket.run.wave.wave import TicketWave
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_limit, a_task
from tests.module.ticket.run.tool.first import StandInFirstTool
from tests.module.ticket.run.tool.second import StandInSecondTool
from tests.module.ticket.run.wave.credit.share.limited_tool import StandInLimitedTool


class TestWaveShare:
    def _policy(self, provider: str, requests: int) -> CreditPolicy:
        return CreditPolicy.model_validate({"budgets": {provider: {"requests-per-minute": requests}}})

    def _check(self, tmp_path: Path, policy: CreditPolicy) -> CreditCheck:
        return CreditCheck(policy, folder=tmp_path / "credits", poll_interval_s=0.01)

    def _wave(
        self,
        root: Path,
        tasks: List[PlanTask],
        adapter: AiToolAdapter,
        credit: CreditCheck,
        routing: Optional[AgentRouting] = None,
    ) -> TicketWave:
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        progress = TicketProgressFile(root / "docs" / "tickets" / TICKET)
        progress.create()
        integration = TicketIntegration(root, TICKET, tasks, recorder, progress, adapter)
        load = TicketTestLoad(a_config())
        return TicketWave(
            root,
            TICKET,
            tasks,
            adapter,
            recorder,
            integration,
            progress,
            load,
            a_limit(),
            routing=routing,
            credit=credit,
        )

    def _waits(self, wave: TicketWave) -> Dict[str, Optional[CreditWait]]:
        journal = wave.recorder.journal()
        assert journal is not None
        return {task.id: task.credit_wait for task in journal.tasks}

    def test_a_worker_waits_for_the_provider_of_its_kind_and_the_journal_shows_the_wait(self, tmp_path: Path) -> None:
        tasks = [a_task("K01", agent="implementer"), a_task("K02", agent="doc-writer")]
        root = SampleRepository().create(tmp_path / "checkout")
        first = StandInFirstTool(tmp_path / "first", root, tasks)
        second = StandInSecondTool(tmp_path / "second", root, tasks)
        routing = StandInFirstTool.routing(first, second, {"implementer": "codex"})
        policy = self._policy(second.ID, 1)
        holder = self._check(tmp_path, policy)
        held = holder.try_take(second.ID, "other", CreditShare(requests_per_minute=1, tokens_per_minute=0))
        assert isinstance(held, CreditGrant)
        wave = self._wave(root, tasks, first, self._check(tmp_path, policy), routing)

        async def scenario() -> None:
            running = asyncio.create_task(wave.complete(tasks))
            async with asyncio.timeout(20):
                while not (first.runs() and self._waits(wave)["K01"]):
                    assert not running.done(), "the wave ended while the budget was spent"
                    await asyncio.sleep(0.02)
            await asyncio.sleep(0.3)
            wait = self._waits(wave)["K01"]
            assert wait is not None
            assert wait.provider == second.ID
            assert wait.reason == CreditWaitReason.REQUESTS_SPENT
            assert second.runs() == []
            assert second.requests == []
            holder.give_back(held)
            async with asyncio.timeout(20):
                await running

        asyncio.run(scenario())

        assert [task_id for task_id, _ in second.served()] == ["K01"]
        assert self._waits(wave) == {"K01": None, "K02": None}

    def test_the_journal_shows_no_wait_while_a_granted_agent_runs(self, tmp_path: Path) -> None:
        tasks = [a_task("K01")]
        root = SampleRepository().create(tmp_path / "checkout")
        adapter = StandInFirstTool(tmp_path / "first", root, tasks, {"K01": [{"sleep-s": 1.0}]})
        policy = self._policy(adapter.ID, 1)
        holder = self._check(tmp_path, policy)
        held = holder.try_take(adapter.ID, "other", CreditShare(requests_per_minute=1, tokens_per_minute=0))
        assert isinstance(held, CreditGrant)
        wave = self._wave(root, tasks, adapter, self._check(tmp_path, policy))

        async def scenario() -> None:
            running = asyncio.create_task(wave.complete(tasks))
            async with asyncio.timeout(20):
                while not self._waits(wave)["K01"]:
                    assert not running.done(), "the wave ended while the budget was spent"
                    await asyncio.sleep(0.02)
                holder.give_back(held)
                while not adapter.runs():
                    await asyncio.sleep(0.02)
            assert self._waits(wave)["K01"] is None
            assert [grant.task for grant in holder.shares(adapter.ID)] == ["K01"]
            async with asyncio.timeout(20):
                await running

        asyncio.run(scenario())

    def test_every_worker_holds_a_share_when_it_starts_and_gives_it_back(self, tmp_path: Path) -> None:
        tasks = [a_task("K01"), a_task("K02")]
        root = SampleRepository().create(tmp_path / "checkout")
        policy = self._policy("stand-in", 2)
        observer = self._check(tmp_path, policy)
        adapter = StandInLimitedTool(tmp_path / "stand-in", root, tasks, tmp_path / "gauge", 8, check=observer)
        wave = self._wave(root, tasks, adapter, self._check(tmp_path, policy))

        asyncio.run(wave.complete(tasks))

        started = [request.task_id for request in adapter.requests]
        assert sorted(started) == ["K01", "K02"]
        assert all(task_id in holders for task_id, holders in zip(started, adapter.holders, strict=True))
        assert observer.shares(adapter.ID) == []

    @pytest.mark.parametrize(
        ("step", "error"),
        [
            ({}, None),
            ({"answer": {"status": "blocked", "blocked-by": ["src/nobody.py: add a function"]}}, SETicketRunTaskFailed),
            ({"answer": {"status": "failed"}}, SETicketRunTaskFailed),
        ],
        ids=["done", "blocked", "failed"],
    )
    def test_the_share_is_given_back_whatever_the_outcome(
        self, tmp_path: Path, step: Dict[str, JsonValue], error: Optional[Type[SETicketRunTaskFailed]]
    ) -> None:
        tasks = [a_task("K01")]
        root = SampleRepository().create(tmp_path / "checkout")
        policy = self._policy("stand-in", 1)
        observer = self._check(tmp_path, policy)
        steps: Dict[str, List[Dict[str, JsonValue]]] = {"K01": [step, step]} if step else {}
        adapter = StandInLimitedTool(
            tmp_path / "stand-in", root, tasks, tmp_path / "gauge", 8, check=observer, steps=steps
        )
        wave = self._wave(root, tasks, adapter, self._check(tmp_path, policy))

        if error is None:
            asyncio.run(wave.complete(tasks))
        else:
            with pytest.raises(error):
                asyncio.run(wave.complete(tasks))

        assert adapter.holders
        assert all(holders == ["K01"] for holders in adapter.holders)
        assert observer.shares(adapter.ID) == []

    def test_the_share_is_given_back_when_the_worker_raises(self, tmp_path: Path) -> None:
        tasks = [a_task("K01")]
        root = SampleRepository().create(tmp_path / "checkout")
        adapter = StandInFirstTool(tmp_path / "first", root, tasks)
        policy = self._policy(adapter.ID, 1)
        wave = self._wave(root, tasks, adapter, self._check(tmp_path, policy))
        WorktreeFolder(root, TICKET).path.write_text("in the way\n", encoding="utf-8")

        with pytest.raises(NotADirectoryError):
            asyncio.run(wave.complete(tasks))

        assert self._check(tmp_path, policy).shares(adapter.ID) == []

    def test_with_no_credit_section_the_wave_runs_and_writes_nothing_in_the_credit_folder(self, tmp_path: Path) -> None:
        tasks = [a_task("K01"), a_task("K02")]
        root = SampleRepository().create(tmp_path / "checkout")
        adapter = StandInFirstTool(tmp_path / "first", root, tasks)
        wave = self._wave(root, tasks, adapter, self._check(tmp_path, CreditPolicy()))

        asyncio.run(wave.complete(tasks))

        assert sorted(task_id for task_id, _ in adapter.served()) == ["K01", "K02"]
        assert not (tmp_path / "credits").exists()
        assert self._waits(wave) == {"K01": None, "K02": None}
