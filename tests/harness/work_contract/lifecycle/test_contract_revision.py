from __future__ import annotations

# Standard library imports
from copy import deepcopy

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.contracts.models.exceptions import SEContractTransitionRefusedError
from tests.harness.work_contract.lifecycle.helpers import (
    LATER,
    a_draft,
    a_proposed,
    an_approved,
    dig,
    edited,
    lifecycle,
)


class TestContractRevision:
    def test_the_architect_changing_an_approved_contract_raises_the_version_and_returns_it_to_draft(self) -> None:
        approved = an_approved()
        changed = lifecycle().change(approved, edited(approved), "Architect", LATER)
        assert changed["state"] == "Draft"
        assert changed["version"] == 2
        assert changed["base_branch"] == "main"

    def test_a_revision_clears_the_approval_and_the_flags(self) -> None:
        approved = an_approved()
        changed = lifecycle().change(approved, edited(approved), "Architect", LATER)
        assert changed["approval"] is None
        assert changed["flags"] == []

    def test_a_revision_keeps_the_previous_content_and_its_digest_in_the_history(self) -> None:
        approved = an_approved()
        before = lifecycle().digest(approved)
        changed = lifecycle().change(approved, edited(approved), "Architect", LATER)
        assert len(changed["history"]) == 1
        assert dig(changed, "history", 0, "digest") == before

    def test_a_revision_is_audited_as_applied(self) -> None:
        approved = an_approved()
        changed = lifecycle().change(approved, edited(approved), "Architect", LATER)
        assert len(changed["audit"]) == len(approved["audit"]) + 1
        assert dig(changed, "audit", -1, "result") == "applied"
        assert dig(changed, "audit", -1, "version") == 2

    def test_a_proposed_contract_changed_by_the_architect_returns_to_draft(self) -> None:
        proposed = a_proposed()
        changed = lifecycle().change(proposed, edited(proposed), "Architect", LATER)
        assert changed["state"] == "Draft"
        assert changed["version"] == 2

    def test_the_same_content_changes_nothing(self) -> None:
        approved = an_approved()
        assert lifecycle().change(approved, deepcopy(approved), "Architect", LATER) == approved

    def test_the_contract_it_was_given_is_left_untouched(self) -> None:
        approved = an_approved()
        before = deepcopy(approved)
        lifecycle().change(approved, edited(approved), "Architect", LATER)
        assert approved == before

    @pytest.mark.parametrize(
        "role", ["Backend Engineer", "Frontend Engineer", "Test Engineer", "Code Reviewer", "Release Engineer", ""]
    )
    def test_a_role_other_than_the_architect_cannot_change_the_contract(self, role: str) -> None:
        approved = an_approved()
        with pytest.raises(SEContractTransitionRefusedError):
            lifecycle().change(approved, edited(approved), role, LATER)

    @pytest.mark.parametrize("state", ["Refused", "Closed", "Abandoned"])
    def test_a_contract_in_an_end_state_cannot_be_changed(self, state: str) -> None:
        contract = a_draft()
        contract["state"] = state
        with pytest.raises(SEContractTransitionRefusedError):
            lifecycle().change(contract, edited(contract), "Architect", LATER)
