from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Callable, ClassVar, List, Optional

import pytest

from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.grant.exception import SECreditGrantInvalidProvider
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.provider import ProviderBudget


class TestCreditCheckActiveHold:
    START: ClassVar[datetime] = datetime(2030, 1, 1, 12, 0, 0, tzinfo=UTC)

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
        return CreditCheck(policy, folder=folder, clock=clock)

    @pytest.fixture
    def other(self, policy: CreditPolicy, folder: Path, clock: Callable[[], datetime]) -> CreditCheck:
        return CreditCheck(policy, folder=folder, clock=clock)

    @pytest.mark.parametrize("provider", ["anthropic", "openai"])
    def test_a_provider_without_a_hold_has_no_active_hold_and_no_folder_is_made(
        self, check: CreditCheck, folder: Path, provider: str
    ) -> None:
        assert check.active_hold(provider) is None
        assert not folder.exists()

    @pytest.mark.parametrize("provider", ["anthropic", "openai"])
    def test_a_reported_hold_is_active_for_another_check_until_its_end(
        self, provider: str, check: CreditCheck, other: CreditCheck, moment: List[datetime]
    ) -> None:
        hold = check.report_rate_limit(provider, delay_s=10.0)
        moment[0] = self.START + timedelta(seconds=9, milliseconds=999)
        assert other.active_hold(provider) == hold

    @pytest.mark.parametrize("elapsed_s", [10.0, 10.001, 3600.0])
    def test_a_hold_is_no_longer_active_from_its_end(
        self, check: CreditCheck, other: CreditCheck, moment: List[datetime], elapsed_s: float
    ) -> None:
        check.report_rate_limit("anthropic", delay_s=10.0)
        moment[0] = self.START + timedelta(seconds=elapsed_s)
        assert other.active_hold("anthropic") is None

    @pytest.mark.parametrize("delay_s", [None, 2.0, 600.0])
    def test_a_report_during_an_active_hold_changes_nothing_and_returns_the_current_hold(
        self, check: CreditCheck, other: CreditCheck, moment: List[datetime], delay_s: Optional[float]
    ) -> None:
        first = check.report_rate_limit("anthropic", task="t0")
        moment[0] = self.START + timedelta(seconds=5)
        second = other.report_rate_limit("anthropic", delay_s=delay_s, task="t1")
        assert second == first
        assert check.active_hold("anthropic") == first
        assert second.until == self.START + timedelta(seconds=30)
        assert second.backoff_step == 1

    def test_a_report_ignored_by_an_active_hold_does_not_advance_the_back_off(
        self, check: CreditCheck, moment: List[datetime]
    ) -> None:
        check.report_rate_limit("anthropic")
        check.report_rate_limit("anthropic")
        moment[0] = self.START + timedelta(seconds=31)
        hold = check.report_rate_limit("anthropic")
        assert hold.until == moment[0] + timedelta(seconds=60)
        assert hold.backoff_step == 2

    @pytest.mark.parametrize("task", ["t7", None])
    def test_the_task_that_met_the_rate_limit_is_read_back_by_another_check(
        self, check: CreditCheck, other: CreditCheck, task: Optional[str]
    ) -> None:
        assert check.report_rate_limit("anthropic", delay_s=10.0, task=task).met_by == task
        hold = other.active_hold("anthropic")
        assert hold is not None
        assert hold.met_by == task

    @pytest.mark.parametrize("provider", ["../x", "Anthropic"])
    def test_a_provider_that_is_not_an_id_is_refused(self, check: CreditCheck, tmp_path: Path, provider: str) -> None:
        with pytest.raises(SECreditGrantInvalidProvider):
            check.active_hold(provider)
        assert sorted(path.name for path in tmp_path.iterdir()) == []
