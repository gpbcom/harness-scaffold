from __future__ import annotations

import asyncio
import subprocess
import sys
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, List

import pytest

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.gate import LimitGate
from hscaffold.engine.orchestrator.limit.machine.meter import MachineMeter
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.core.config.orchestrator.config import OrchestratorConfig
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.run.agent.stand_in_ai_tool import StandInAiToolAdapter


class TestThrottleParity:
    START: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)
    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=1, tokens_per_minute=0)
    TAKE_AND_EXIT: ClassVar[str] = """\
import sys
from pathlib import Path
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare

policy = CreditPolicy(budgets={"anthropic": {"requests-per-minute": 1}})
share = CreditShare(requests_per_minute=1, tokens_per_minute=0)
CreditCheck(policy, folder=Path(sys.argv[1])).try_take("anthropic", "ended", share)
"""

    def a_check(self, folder: Path, requests: int, moment: List[datetime]) -> CreditCheck:
        budget = CreditBudget.model_validate({"requests-per-minute": requests})
        return CreditCheck(CreditPolicy(budgets={"anthropic": budget}), folder=folder, clock=lambda: moment[0])

    def test_two_sessions_share_the_cap_on_agents(self, tmp_path: Path) -> None:
        """Proves the parity rows of ``TKT-35`` and ``.claude/hooks/throttle.py``."""
        moment = [self.START]
        first = self.a_check(tmp_path, 2, moment)
        second = self.a_check(tmp_path, 2, moment)
        held = first.try_take("anthropic", "a", self.SHARE)
        second.try_take("anthropic", "b", self.SHARE)

        wait = second.try_take("anthropic", "c", self.SHARE)

        assert isinstance(held, CreditGrant)
        assert isinstance(wait, CreditWait)
        first.give_back(held)
        assert isinstance(second.try_take("anthropic", "c", self.SHARE), CreditGrant)

    def test_a_rate_limit_holds_every_session_and_backs_off(self, tmp_path: Path) -> None:
        """Proves the parity rows of ``TKT-35`` and ``.claude/hooks/throttle.py``."""
        moment = [self.START]
        first = self.a_check(tmp_path, 5, moment)
        second = self.a_check(tmp_path, 5, moment)
        running = first.try_take("anthropic", "running", self.SHARE)

        hold = first.report_rate_limit("anthropic")
        wait = second.try_take("anthropic", "next", self.SHARE)

        assert isinstance(wait, CreditWait)
        assert wait.reason == CreditWaitReason.RATE_LIMITED
        assert [grant.task for grant in first.shares("anthropic")] == ["running"]
        assert isinstance(running, CreditGrant)
        moment[0] = hold.until + timedelta(seconds=1)
        again = second.report_rate_limit("anthropic")
        assert again.until - moment[0] == 2 * (hold.until - self.START)

    def test_the_share_of_an_ended_session_is_released(self, tmp_path: Path) -> None:
        """Proves the parity rows of ``TKT-35`` and ``.claude/hooks/throttle.py``."""
        subprocess.run([sys.executable, "-c", self.TAKE_AND_EXIT, str(tmp_path)], check=True)
        check = self.a_check(tmp_path, 1, [datetime.now(UTC)])

        assert isinstance(check.try_take("anthropic", "next", self.SHARE), CreditGrant)

    def test_a_run_starts_no_more_agents_than_its_cap(self, machine_meter: MachineMeter) -> None:
        """Proves the parity row of ``TKT-35``."""
        gate = LimitGate(machine_meter, OrchestratorConfig.model_validate({"max-agents": 8}))

        assert gate.startable(12, 5) == 3
        assert gate.may_start(8) is False

    @pytest.mark.xfail(strict=True, reason="The engine lacks a cap on the agents started in a minute.")
    def test_the_starts_of_a_minute_are_capped(self, tmp_path: Path) -> None:
        """Proves the parity row of ``TKT-35``."""
        check = self.a_check(tmp_path, 2, [self.START])
        for task in ("a", "b"):
            grant = check.try_take("anthropic", task, self.SHARE)
            assert isinstance(grant, CreditGrant)
            check.give_back(grant)

        assert isinstance(check.try_take("anthropic", "c", self.SHARE), CreditWait)

    @pytest.mark.xfail(strict=True, reason="The engine lacks a credit check in front of the agents it starts.")
    def test_an_agent_is_not_started_while_the_provider_is_held(
        self,
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        anthropic_adapter: Callable[[], StandInAiToolAdapter],
        started_log: Path,
    ) -> None:
        """Proves the parity rows of ``TKT-35`` and ``.claude/hooks/throttle.py``."""
        home = tmp_path / "home"
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        hold = CreditCheck(CreditPolicy()).report_rate_limit("anthropic", 3)
        request = AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "Do the work.", str(tmp_path), 60)
        asked = time.time()

        asyncio.run(AgentRunFactory(anthropic_adapter(), request).create().execute())

        assert asked < hold.until.timestamp()
        assert float(started_log.read_text(encoding="utf-8")) >= hold.until.timestamp()
