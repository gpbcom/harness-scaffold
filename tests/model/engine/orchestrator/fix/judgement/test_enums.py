from __future__ import annotations

# First-party imports
from hscaffold.model.engine.orchestrator.fix.judgement.enums import ClaimDecision


class TestEnums:
    def test_the_claim_decisions_are_kebab_case_values(self) -> None:
        assert {decision.name: decision.value for decision in ClaimDecision} == {
            "FIX": "fix",
            "GIVE": "give",
            "NEEDLESS": "needless",
            "RETURN": "return",
            "STOP_OUTSIDE": "stop-outside",
            "STOP_PLAN": "stop-plan",
            "STOP_REBUILD": "stop-rebuild",
            "STOP_UNOWNED": "stop-unowned",
        }
