from __future__ import annotations

# Standard library imports
from copy import deepcopy

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.contracts.models.exceptions import SEContractTransitionRefusedError
from tests.harness.work_contract.lifecycle.helpers import (
    LATER,
    MAINTAINER,
    NOW,
    a_decision,
    a_draft,
    a_gap_draft,
    a_proposed,
    an_overlapping_draft,
    dig,
    edited,
    lifecycle,
)


class TestContractApproval:
    def test_proposing_a_draft_stores_its_flags_and_the_date(self) -> None:
        proposed = a_proposed(a_gap_draft())
        assert proposed["state"] == "Proposed"
        assert proposed["proposed_on"] == NOW
        assert dig(proposed, "flags", 0, "code") == "criterion-without-check"

    def test_an_overlap_can_be_proposed_and_is_flagged(self) -> None:
        proposed = a_proposed(an_overlapping_draft())
        assert dig(proposed, "flags", 0, "kind") == "overlap"

    def test_a_proposed_contract_cannot_be_proposed_again(self) -> None:
        with pytest.raises(SEContractTransitionRefusedError):
            lifecycle().propose(a_proposed(), NOW)

    def test_a_contract_with_field_errors_cannot_be_proposed(self) -> None:
        draft = a_draft()
        draft["required_checks"] = []
        with pytest.raises(SEContractTransitionRefusedError):
            lifecycle().propose(draft, NOW)

    def test_the_digest_is_a_sha256_hex_of_the_content(self) -> None:
        value = lifecycle().digest(a_draft())
        assert len(value) == 64
        assert set(value) <= set("0123456789abcdef")

    def test_the_digest_ignores_the_state_the_flags_and_the_audit(self) -> None:
        assert lifecycle().digest(a_proposed()) == lifecycle().digest(a_draft())

    def test_the_digest_changes_with_the_content(self) -> None:
        assert lifecycle().digest(edited(a_draft())) != lifecycle().digest(a_draft())

    def test_a_maintainer_approves_a_clean_proposed_contract(self) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(), LATER)
        assert result["result"] == "applied"
        assert result["stop_run"] is False
        assert dig(result, "contract", "state") == "Approved"

    def test_the_approval_records_who_which_version_which_commit_and_the_digest(self) -> None:
        proposed = a_proposed()
        result = lifecycle().decide(proposed, a_decision(), LATER)
        assert dig(result, "contract", "approval") == {
            "by": MAINTAINER,
            "version": 1,
            "starting_commit": "a3f9c21",
            "digest": lifecycle().digest(proposed),
            "on": LATER,
        }

    def test_the_approval_is_audited_as_applied(self) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(), LATER)
        entry = dig(result, "contract", "audit", -1)
        assert isinstance(entry, dict)
        assert entry["actor"] == MAINTAINER
        assert entry["action"] == "approve"
        assert entry["version"] == 1
        assert entry["result"] == "applied"

    def test_a_revision_sends_the_contract_back_to_draft_with_the_same_version(self) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(action="revise", comment="Split K02."), LATER)
        assert dig(result, "contract", "state") == "Draft"
        assert dig(result, "contract", "version") == 1
        assert dig(result, "contract", "approval") is None
        assert dig(result, "contract", "audit", -1, "reason") == "Split K02."
        assert dig(result, "contract", "audit", -1, "result") == "applied"

    def test_a_refusal_closes_the_contract_as_refused(self) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(action="refuse", comment="Wrong plan."), LATER)
        assert dig(result, "contract", "state") == "Refused"
        assert dig(result, "contract", "audit", -1, "result") == "applied"

    def test_a_gap_accepted_with_a_reason_is_marked_accepted(self) -> None:
        proposed = a_proposed(a_gap_draft())
        subject = dig(proposed, "flags", 0, "subject")
        result = lifecycle().decide(
            proposed, a_decision(action="accept-gap", subject=subject, comment="Checked by hand."), LATER
        )
        assert result["result"] == "applied"
        assert dig(result, "contract", "state") == "Proposed"
        accepted = dig(result, "contract", "flags", 0, "accepted")
        assert isinstance(accepted, dict)
        assert accepted["by"] == MAINTAINER
        assert accepted["reason"] == "Checked by hand."

    def test_an_approval_passes_once_the_gap_is_accepted(self) -> None:
        proposed = a_proposed(a_gap_draft())
        subject = dig(proposed, "flags", 0, "subject")
        accepted = lifecycle().decide(proposed, a_decision(action="accept-gap", subject=subject), LATER)
        result = lifecycle().decide(accepted["contract"], a_decision(), LATER)
        assert result["result"] == "applied"
        assert dig(result, "contract", "state") == "Approved"

    def test_deciding_does_not_change_the_contract_it_was_given(self) -> None:
        proposed = a_proposed()
        before = deepcopy(proposed)
        lifecycle().decide(proposed, a_decision(), LATER)
        assert proposed == before
