from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.budget.budget import CreditBudget
from hscaffold.model.engine.orchestrator.limit.credit.grant.grant import CreditGrant
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.engine.orchestrator.limit.credit.policy.provider.provider import ProviderBudget
from hscaffold.model.engine.orchestrator.limit.credit.share.share import CreditShare
from hscaffold.model.engine.orchestrator.limit.credit.wait.enums import CreditWaitReason
from hscaffold.model.engine.orchestrator.limit.credit.wait.wait import CreditWait
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestRoutedCredit:
    @pytest.fixture
    def routing(self, config_of: Callable[..., HarnessConfig], adapters: Dict[str, AiToolAdapter]) -> AgentRouting:
        return AgentRouting(config_of({"reviewer": "codex"}), adapters=adapters)

    @pytest.fixture
    def check(self, tmp_path: Path) -> CreditCheck:
        budget = CreditBudget.model_validate({"requests-per-minute": 30, "tokens-per-minute": 1000})
        policy = CreditPolicy(
            budgets=[ProviderBudget(provider=name, budget=budget) for name in ("first-tool", "second-provider")]
        )
        return CreditCheck(policy, folder=tmp_path / "credits")

    def test_kinds_routed_to_two_tools_draw_on_two_providers(self, routing: AgentRouting) -> None:
        assert routing.provider_for(AgentKind.IMPLEMENTER) != routing.provider_for(AgentKind.REVIEWER)

    def test_a_rate_limit_of_the_reviewer_s_provider_does_not_hold_the_workers(
        self, routing: AgentRouting, check: CreditCheck
    ) -> None:
        reviewer = routing.provider_for(AgentKind.REVIEWER)
        worker = routing.provider_for(AgentKind.IMPLEMENTER)
        share = CreditShare(requests_per_minute=10, tokens_per_minute=100)

        check.report_rate_limit(reviewer, delay_s=60)
        held = check.try_take(reviewer, "review", share)
        granted = check.try_take(worker, "work", share)

        assert isinstance(held, CreditWait)
        assert held.reason == CreditWaitReason.RATE_LIMITED
        assert isinstance(granted, CreditGrant)
        assert [grant.task for grant in check.shares(worker)] == ["work"]
        assert check.shares(reviewer) == []
