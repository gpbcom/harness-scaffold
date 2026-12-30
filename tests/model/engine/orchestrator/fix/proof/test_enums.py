from __future__ import annotations

# First-party imports
from hscaffold.model.engine.orchestrator.fix.proof.enums import ClaimOutcome


class TestEnums:
    def test_the_claim_outcomes_are_kebab_case_values(self) -> None:
        assert {outcome.name: outcome.value for outcome in ClaimOutcome} == {
            "NOT_PROVED": "not-proved",
            "PROVED_ON_TREE": "proved-on-tree",
            "PROVED_WITH_CHANGE": "proved-with-change",
            "UNCHECKED": "unchecked",
        }
