from __future__ import annotations

# Standard library imports
import asyncio
import logging
import shutil
import time
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.limit.credit.grant.exception import SECreditGrantInvalidProvider
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.ticket.exception import SETicketConfigRefused, SETicketModuleOff
from hscaffold.module.ticket.run.wave.credit.credit import WaveCredit
from tests.core.git.sample_repository import SampleRepository
from tests.module.ticket.run.helpers import TICKET, a_config, a_task
from tests.module.ticket.run.tool.first import StandInFirstTool
from tests.module.ticket.run.tool.second import StandInSecondTool


class TestWaveCredit:
    LOGGER_NAME: ClassVar[str] = "hscaffold.module.ticket.run.wave.credit.credit"
    PROVIDER: ClassVar[str] = "first-tool"
    TIMEOUT_S: ClassVar[float] = 10.0

    def _root(self, tmp_path: Path) -> Path:
        return SampleRepository().create(tmp_path / "checkout")

    def _adapter(self, tmp_path: Path, root: Path) -> StandInFirstTool:
        return StandInFirstTool(tmp_path / "first", root, [a_task("K01"), a_task("K02")])

    def _recorder(self, root: Path) -> JournalRecorder:
        tasks = [a_task("K01"), a_task("K02")]
        recorder = JournalRecorder(root / ".git", TICKET)
        own_files = sorted({name for task in tasks for name in task.files})
        recorder.begin(own_files, [task.model_dump(mode="json", by_alias=True) for task in tasks])
        return recorder

    def _check(self, tmp_path: Path, requests_per_minute: Optional[int] = None) -> CreditCheck:
        policy = CreditPolicy()
        if requests_per_minute is not None:
            budget = {"requests-per-minute": requests_per_minute}
            policy = CreditPolicy.model_validate({"budgets": {self.PROVIDER: budget}})
        return CreditCheck(policy, folder=tmp_path / "credits", poll_interval_s=0.01)

    def _credit(
        self,
        tmp_path: Path,
        requests_per_minute: Optional[int] = None,
    ) -> WaveCredit:
        root = self._root(tmp_path)
        return WaveCredit(
            root,
            self._recorder(root),
            self._adapter(tmp_path, root),
            credit=self._check(tmp_path, requests_per_minute),
        )

    def _wait_of(self, recorder: JournalRecorder, task_id: str) -> Optional[CreditWait]:
        journal = recorder.journal()
        assert journal is not None
        task = journal.task(task_id)
        assert task is not None
        return task.credit_wait

    def _write_config(self, root: Path, orchestrator: Optional[Dict[str, JsonValue]], tickets: bool = True) -> None:
        data = a_config().model_dump(mode="json", by_alias=True, exclude_none=True)
        data["modules"]["tickets"] = tickets
        if orchestrator is not None:
            data["orchestrator"] = orchestrator
        (root / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def _unchecked(self, tmp_path: Path) -> WaveCredit:
        root = self._root(tmp_path)
        return WaveCredit(root, self._recorder(root), self._adapter(tmp_path, root))

    def test_the_share_is_one_request_and_no_tokens(self) -> None:
        assert CreditShare(requests_per_minute=1, tokens_per_minute=0) == WaveCredit.SHARE

    @pytest.mark.parametrize(
        ("kind", "provider"),
        [(AgentKind.IMPLEMENTER, "first-tool"), (AgentKind.DOC_WRITER, "second-tool")],
    )
    def test_with_a_routing_the_provider_is_the_one_of_the_routed_tool(
        self, tmp_path: Path, kind: AgentKind, provider: str
    ) -> None:
        root = self._root(tmp_path)
        first = self._adapter(tmp_path, root)
        second = StandInSecondTool(tmp_path / "second", root, [a_task("K01")])
        routing: AgentRouting = StandInFirstTool.routing(first, second, {"doc-writer": "codex"})
        credit = WaveCredit(root, self._recorder(root), first, routing=routing)

        assert credit.provider_for(kind) == routing.provider_for(kind) == provider

    @pytest.mark.parametrize(("catalog_provider", "provider"), [("anthropic", "anthropic"), (None, "first-tool")])
    def test_with_no_routing_the_provider_is_the_catalog_provider_else_the_id_of_the_adapter(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        catalog_provider: Optional[str],
        provider: str,
    ) -> None:
        monkeypatch.setattr(StandInFirstTool, "CATALOG_PROVIDER", catalog_provider)
        credit = self._credit(tmp_path)

        assert credit.provider_for(AgentKind.IMPLEMENTER) == provider

    def test_a_share_is_granted_for_the_provider_and_the_task(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path, requests_per_minute=5)

        grant = asyncio.run(credit.take("K01", AgentKind.IMPLEMENTER))

        assert isinstance(grant, CreditGrant)
        assert (grant.provider, grant.task) == (self.PROVIDER, "K01")
        assert grant.share == CreditShare(requests_per_minute=1, tokens_per_minute=0)
        assert credit.credit is not None
        assert [live.share for live in credit.credit.shares(self.PROVIDER)] == [WaveCredit.SHARE]

    def test_with_no_budget_and_no_hold_the_grant_is_immediate_and_nothing_is_written(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path)
        journal = credit.recorder.location().read_bytes()

        grant = asyncio.run(credit.take("K01", AgentKind.IMPLEMENTER))

        assert grant.share_id is None
        assert credit.recorder.location().read_bytes() == journal
        assert not (tmp_path / "credits").exists()

    def test_a_spent_budget_records_the_wait_until_a_share_is_given_back(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path, requests_per_minute=1)

        async def scenario() -> CreditGrant:
            first = await credit.take("K01", AgentKind.IMPLEMENTER)
            second = asyncio.create_task(credit.take("K02", AgentKind.IMPLEMENTER))
            await self._until(lambda: self._wait_of(credit.recorder, "K02") is not None)
            wait = self._wait_of(credit.recorder, "K02")
            assert wait is not None
            assert (wait.reason, wait.provider, wait.task) == (CreditWaitReason.REQUESTS_SPENT, self.PROVIDER, "K02")
            written = credit.recorder.location().stat().st_mtime_ns
            await asyncio.sleep(0.1)
            assert not second.done()
            assert credit.recorder.location().stat().st_mtime_ns == written
            credit.give_back(first)
            return await asyncio.wait_for(second, self.TIMEOUT_S)

        grant = asyncio.run(scenario())

        assert grant.task == "K02"
        assert self._wait_of(credit.recorder, "K02") is None

    def test_an_active_hold_records_a_rate_limited_wait(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path)
        assert credit.credit is not None
        hold = credit.credit.report_rate_limit(self.PROVIDER, delay_s=1.0)

        async def scenario() -> CreditGrant:
            taking = asyncio.create_task(credit.take("K01", AgentKind.IMPLEMENTER))
            await self._until(lambda: self._wait_of(credit.recorder, "K01") is not None)
            wait = self._wait_of(credit.recorder, "K01")
            assert wait is not None
            assert (wait.reason, wait.provider, wait.until) == (
                CreditWaitReason.RATE_LIMITED,
                self.PROVIDER,
                hold.until,
            )
            return await asyncio.wait_for(taking, self.TIMEOUT_S)

        grant = asyncio.run(scenario())

        assert grant.task == "K01"
        assert self._wait_of(credit.recorder, "K01") is None

    def test_a_take_not_recorded_waits_and_writes_nothing_to_the_journal(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path, requests_per_minute=1)
        journal = credit.recorder.location().read_bytes()

        async def scenario() -> CreditGrant:
            first = await credit.take("K01", AgentKind.IMPLEMENTER, record=False)
            second = asyncio.create_task(credit.take("K02", AgentKind.IMPLEMENTER, record=False))
            await asyncio.sleep(0.1)
            assert not second.done()
            assert credit.recorder.location().read_bytes() == journal
            credit.give_back(first)
            return await asyncio.wait_for(second, self.TIMEOUT_S)

        grant = asyncio.run(scenario())

        assert grant.share_id is not None
        assert credit.recorder.location().read_bytes() == journal

    def test_a_cancelled_take_clears_the_wait_it_recorded(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path)
        assert credit.credit is not None
        credit.credit.report_rate_limit(self.PROVIDER, delay_s=60.0)

        async def scenario() -> None:
            taking = asyncio.create_task(credit.take("K01", AgentKind.IMPLEMENTER))
            await self._until(lambda: self._wait_of(credit.recorder, "K01") is not None)
            taking.cancel()
            with pytest.raises(asyncio.CancelledError):
                await taking

        asyncio.run(scenario())

        assert self._wait_of(credit.recorder, "K01") is None

    def test_a_journal_that_cannot_be_written_is_warned_of_and_the_wait_goes_on(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        root = self._root(tmp_path)
        check = self._check(tmp_path)
        credit = WaveCredit(root, JournalRecorder(root / ".git", TICKET), self._adapter(tmp_path, root), credit=check)
        check.report_rate_limit(self.PROVIDER, delay_s=0.2)

        with caplog.at_level(logging.WARNING):
            grant = asyncio.run(asyncio.wait_for(credit.take("K01", AgentKind.IMPLEMENTER), self.TIMEOUT_S))

        assert grant.task == "K01"
        assert (self.LOGGER_NAME, logging.WARNING) in [(record.name, record.levelno) for record in caplog.records]

    def test_a_provider_that_is_no_provider_id_is_refused(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(StandInFirstTool, "CATALOG_PROVIDER", "Not A Provider")
        credit = self._credit(tmp_path)

        with pytest.raises(SECreditGrantInvalidProvider):
            asyncio.run(credit.take("K01", AgentKind.IMPLEMENTER))

    def test_a_share_given_back_is_free_for_the_next_take(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path, requests_per_minute=1)
        first = asyncio.run(credit.take("K01", AgentKind.IMPLEMENTER))

        credit.give_back(first)

        assert credit.credit is not None
        assert credit.credit.shares(self.PROVIDER) == []
        second = asyncio.run(asyncio.wait_for(credit.take("K02", AgentKind.IMPLEMENTER), self.TIMEOUT_S))
        assert second.task == "K02"

    def test_a_share_that_cannot_be_given_back_is_warned_of_and_never_raised(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        credit = self._credit(tmp_path, requests_per_minute=1)
        grant = asyncio.run(credit.take("K01", AgentKind.IMPLEMENTER))
        folder = tmp_path / "credits" / self.PROVIDER
        shutil.rmtree(folder)
        folder.write_text("not a folder", encoding="utf-8")

        with caplog.at_level(logging.WARNING):
            credit.give_back(grant)

        assert (self.LOGGER_NAME, logging.WARNING) in [(record.name, record.levelno) for record in caplog.records]

    @pytest.mark.parametrize(
        ("orchestrator", "budgets"),
        [
            (None, []),
            ({"max-agents": 2}, []),
            ({"credit": {"budgets": {"anthropic": {"requests-per-minute": 3}}}}, ["anthropic"]),
        ],
    )
    def test_with_no_check_given_one_is_built_once_from_the_credit_of_harness_yaml(
        self, tmp_path: Path, orchestrator: Optional[Dict[str, JsonValue]], budgets: List[str]
    ) -> None:
        credit = self._unchecked(tmp_path)
        self._write_config(credit.root, orchestrator)
        assert credit.credit is None

        check = credit.credit_check()

        assert [entry.provider for entry in check.policy.budgets] == budgets
        assert credit.credit_check() is check
        assert credit.credit is check

    def test_with_no_harness_yaml_the_check_has_no_budget(self, tmp_path: Path) -> None:
        credit = self._unchecked(tmp_path)

        assert credit.credit_check().policy == CreditPolicy()

    def test_the_given_check_is_the_one_used(self, tmp_path: Path) -> None:
        credit = self._credit(tmp_path)

        assert credit.credit_check() is credit.credit

    def test_a_harness_yaml_that_cannot_be_used_is_refused(self, tmp_path: Path) -> None:
        credit = self._unchecked(tmp_path)
        (credit.root / "harness.yaml").write_text("project: [", encoding="utf-8")

        with pytest.raises(SETicketConfigRefused):
            credit.credit_check()

    def test_a_harness_yaml_with_the_tickets_module_off_is_refused(self, tmp_path: Path) -> None:
        credit = self._unchecked(tmp_path)
        self._write_config(credit.root, None, tickets=False)

        with pytest.raises(SETicketModuleOff):
            credit.credit_check()

    async def _until(self, condition: Callable[[], bool]) -> None:
        deadline = time.monotonic() + self.TIMEOUT_S
        while not condition():
            assert time.monotonic() < deadline, "the condition never held"
            await asyncio.sleep(0.01)
