from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, List

import pytest

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.credit.exception import (
    SECreditDelayError,
    SECreditShareAboveBudgetError,
    SECreditTimeoutError,
)
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.grant.exception import SECreditGrantInvalidProvider
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.provider import ProviderBudget
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait


class TestCreditCheck:
    START: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)
    SHARE: ClassVar[CreditShare] = CreditShare(requests_per_minute=10, tokens_per_minute=100)

    @pytest.fixture
    def moment(self) -> List[datetime]:
        return [self.START]

    @pytest.fixture
    def clock(self, moment: List[datetime]) -> Callable[[], datetime]:
        return lambda: moment[0]

    @pytest.fixture
    def folder(self, tmp_path: Path) -> Path:
        return tmp_path / "credits"

    @pytest.fixture
    def policy(self) -> CreditPolicy:
        return CreditPolicy(
            budgets=[
                ProviderBudget(
                    provider="anthropic",
                    budget=CreditBudget.model_validate({"requests-per-minute": 30, "tokens-per-minute": 1000}),
                )
            ]
        )

    @pytest.fixture
    def check(self, policy: CreditPolicy, folder: Path, clock: Callable[[], datetime]) -> CreditCheck:
        return CreditCheck(policy, folder=folder, clock=clock, poll_interval_s=0.05)

    @pytest.fixture
    def other(self, policy: CreditPolicy, folder: Path, clock: Callable[[], datetime]) -> CreditCheck:
        return CreditCheck(policy, folder=folder, clock=clock, poll_interval_s=0.05)

    def _grant(self, check: CreditCheck, task: str, share: CreditShare) -> CreditGrant:
        grant = check.try_take("anthropic", task, share)
        assert isinstance(grant, CreditGrant)
        return grant

    def _grants(self, check: CreditCheck, count: int) -> List[CreditGrant]:
        return [self._grant(check, f"t{n}", self.SHARE) for n in range(count)]

    def test_the_folder_defaults_to_the_credits_folder_of_the_home(self, policy: CreditPolicy) -> None:
        assert CreditCheck(policy).folder == Path.home() / ".hscaffold" / "credits"

    def test_three_tries_are_granted_and_the_fourth_waits_for_requests(self, check: CreditCheck) -> None:
        grants = self._grants(check, 3)
        assert all(grant.share_id for grant in grants)
        wait = check.try_take("anthropic", "t3", self.SHARE)
        assert isinstance(wait, CreditWait)
        assert wait.reason == CreditWaitReason.REQUESTS_SPENT

    def test_a_token_bound_budget_waits_for_tokens(self, check: CreditCheck) -> None:
        big = CreditShare(requests_per_minute=10, tokens_per_minute=400)
        check.try_take("anthropic", "t0", big)
        check.try_take("anthropic", "t1", big)
        wait = check.try_take("anthropic", "t2", big)
        assert isinstance(wait, CreditWait)
        assert wait.reason == CreditWaitReason.TOKENS_SPENT

    def test_giving_one_grant_back_lets_the_next_try_through(self, check: CreditCheck) -> None:
        grants = self._grants(check, 3)
        assert isinstance(check.try_take("anthropic", "t3", self.SHARE), CreditWait)
        check.give_back(grants[0])
        assert self._grant(check, "t3", self.SHARE).share_id

    def test_two_checks_on_the_same_folder_draw_on_the_same_budget(
        self, check: CreditCheck, other: CreditCheck
    ) -> None:
        check.try_take("anthropic", "t0", self.SHARE)
        check.try_take("anthropic", "t1", self.SHARE)
        other.try_take("anthropic", "t2", self.SHARE)
        assert isinstance(check.try_take("anthropic", "t3", self.SHARE), CreditWait)
        assert isinstance(other.try_take("anthropic", "t4", self.SHARE), CreditWait)
        assert len(other.shares("anthropic")) == 3

    def test_a_provider_without_a_budget_is_always_granted_and_nothing_is_written(
        self, check: CreditCheck, folder: Path
    ) -> None:
        for n in range(5):
            grant = check.try_take("openai", f"t{n}", self.SHARE)
            assert isinstance(grant, CreditGrant)
            assert grant.share_id is None
        assert not folder.exists() or list(folder.rglob("*")) == []

    @pytest.mark.parametrize(
        "share",
        [
            CreditShare(requests_per_minute=31, tokens_per_minute=0),
            CreditShare(requests_per_minute=0, tokens_per_minute=1001),
        ],
    )
    def test_a_share_above_the_whole_budget_is_refused_by_try_take(
        self, check: CreditCheck, share: CreditShare
    ) -> None:
        with pytest.raises(SECreditShareAboveBudgetError):
            check.try_take("anthropic", "t0", share)

    @pytest.mark.parametrize("provider", ["anthropic", "openai"])
    def test_a_rate_limit_report_holds_the_other_check_until_the_delay_ends(
        self,
        provider: str,
        check: CreditCheck,
        other: CreditCheck,
        moment: List[datetime],
    ) -> None:
        check.report_rate_limit(provider, delay_s=2.0)
        wait = other.try_take(provider, "t0", self.SHARE)
        assert isinstance(wait, CreditWait)
        assert wait.reason == CreditWaitReason.RATE_LIMITED
        assert wait.until == self.START + timedelta(seconds=2)
        moment[0] = self.START + timedelta(seconds=2, milliseconds=1)
        assert other.try_take(provider, "t0", self.SHARE).provider == provider

    def test_successive_reports_without_a_delay_back_off_up_to_the_cap(
        self, check: CreditCheck, moment: List[datetime]
    ) -> None:
        delays = []
        for _ in range(6):
            until = check.report_rate_limit("anthropic").until
            delays.append(until - moment[0])
            moment[0] = until + timedelta(milliseconds=1)
        assert delays == [timedelta(seconds=s) for s in (30, 60, 120, 240, 480, 600)]

    def test_a_shorter_delay_never_moves_the_hold_earlier(self, check: CreditCheck) -> None:
        first = check.report_rate_limit("anthropic", delay_s=10.0)
        second = check.report_rate_limit("anthropic", delay_s=2.0)
        assert second.until == first.until

    def test_a_grant_given_back_after_the_last_report_resets_the_back_off(
        self, check: CreditCheck, moment: List[datetime]
    ) -> None:
        check.report_rate_limit("anthropic")
        check.report_rate_limit("anthropic")
        moment[0] = self.START + timedelta(seconds=100)
        grant = self._grant(check, "t0", self.SHARE)
        moment[0] = self.START + timedelta(seconds=110)
        check.give_back(grant)
        hold = check.report_rate_limit("anthropic")
        assert hold.until == moment[0] + timedelta(seconds=30)
        assert hold.backoff_step == 1

    def test_a_grant_given_back_stays_a_no_op_when_given_back_twice(self, check: CreditCheck) -> None:
        grant = self._grant(check, "t0", self.SHARE)
        check.give_back(grant)
        check.give_back(grant)
        assert check.shares("anthropic") == []

    def test_running_agents_keep_their_shares_after_the_budget_is_spent(self, check: CreditCheck) -> None:
        grants = self._grants(check, 3)
        assert isinstance(check.try_take("anthropic", "t3", self.SHARE), CreditWait)
        assert {g.share_id for g in check.shares("anthropic")} == {g.share_id for g in grants}
        for grant in grants:
            check.give_back(grant)
        assert check.shares("anthropic") == []

    def test_running_agents_keep_their_shares_after_a_rate_limit_report(self, check: CreditCheck) -> None:
        grants = self._grants(check, 2)
        check.report_rate_limit("anthropic", delay_s=60.0)
        assert {g.share_id for g in check.shares("anthropic")} == {g.share_id for g in grants}
        for grant in grants:
            check.give_back(grant)
        assert check.shares("anthropic") == []

    def test_waiting_holds_the_wait_of_a_task_until_it_is_granted(self, check: CreditCheck) -> None:
        grants = self._grants(check, 3)
        wait = check.try_take("anthropic", "t3", self.SHARE)
        assert isinstance(wait, CreditWait)
        assert check.waiting == [wait]
        assert [entry.task for entry in check.waiting] == ["t3"]
        assert wait.summary == "waiting for credit: anthropic, requests per minute spent"
        check.give_back(grants[0])
        check.try_take("anthropic", "t3", self.SHARE)
        assert "t3" not in [entry.task for entry in check.waiting]

    def test_waiting_lists_the_tasks_in_the_order_they_first_waited(self, check: CreditCheck) -> None:
        check.report_rate_limit("anthropic", delay_s=5.0)
        for task in ("t4", "t3", "t4"):
            check.try_take("anthropic", task, self.SHARE)
        assert [entry.task for entry in check.waiting] == ["t4", "t3"]

    def test_the_waiting_copy_does_not_change_the_check(self, check: CreditCheck) -> None:
        check.report_rate_limit("anthropic", delay_s=5.0)
        check.try_take("anthropic", "t0", self.SHARE)
        check.waiting.clear()
        assert [entry.task for entry in check.waiting] == ["t0"]

    @pytest.mark.parametrize("delay", [-1.0, float("nan"), float("inf"), True])
    def test_a_bad_delay_is_refused(self, check: CreditCheck, delay: float) -> None:
        with pytest.raises(SECreditDelayError):
            check.report_rate_limit("anthropic", delay_s=delay)

    @pytest.mark.parametrize("provider", ["../x", "Anthropic"])
    def test_a_provider_that_is_not_an_id_is_refused_and_no_folder_is_made(
        self, check: CreditCheck, tmp_path: Path, provider: str
    ) -> None:
        with pytest.raises(SECreditGrantInvalidProvider):
            check.try_take(provider, "t0", self.SHARE)
        assert sorted(path.name for path in tmp_path.iterdir()) == []

    def test_a_share_above_the_whole_budget_is_refused_at_once_by_take(self, check: CreditCheck) -> None:
        share = CreditShare(requests_per_minute=31, tokens_per_minute=0)
        with pytest.raises(SECreditShareAboveBudgetError):
            asyncio.run(check.take("anthropic", "t0", share, timeout_s=5.0))

    def test_take_returns_a_grant_once_another_task_gives_its_credit_back(self, check: CreditCheck) -> None:
        grants = self._grants(check, 3)

        async def give_back_later() -> None:
            await asyncio.sleep(0.2)
            check.give_back(grants[0])

        async def take_while_another_gives_back() -> CreditGrant:
            giver = asyncio.create_task(give_back_later())
            grant = await check.take("anthropic", "t3", self.SHARE, timeout_s=5.0)
            await giver
            return grant

        grant = asyncio.run(take_while_another_gives_back())
        assert grant.share_id
        assert "t3" not in [entry.task for entry in check.waiting]

    def test_take_times_out_and_clears_the_task_from_waiting(self, check: CreditCheck) -> None:
        for n in range(3):
            check.try_take("anthropic", f"t{n}", self.SHARE)
        with pytest.raises(SECreditTimeoutError):
            asyncio.run(check.take("anthropic", "t3", self.SHARE, timeout_s=0.3))
        assert "t3" not in [entry.task for entry in check.waiting]
