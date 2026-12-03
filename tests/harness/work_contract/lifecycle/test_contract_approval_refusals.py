from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.harness.work_contract.lifecycle.helpers import (
    APPROVAL_LABEL,
    LATER,
    a_decision,
    a_draft,
    a_gap_draft,
    a_proposed,
    an_overlapping_draft,
    dig,
    lifecycle,
)


class TestContractApprovalRefusals:
    @pytest.mark.parametrize(
        "overrides",
        [
            {"actor_is_agent": True},
            {"actor_is_agent": True, "actor_is_maintainer": False},
            {"actor_is_maintainer": False},
            {"action": "revise", "actor_is_maintainer": False},
            {"action": "refuse", "actor_is_agent": True},
        ],
    )
    def test_an_agent_or_a_non_maintainer_is_refused_and_audited(self, overrides: Dict[str, JsonValue]) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(**overrides), LATER)
        assert result["result"] == "refused"
        assert result["stop_run"] is False
        assert dig(result, "contract", "state") == "Proposed"
        assert dig(result, "contract", "approval") is None
        assert dig(result, "contract", "audit", -1, "result") == "refused"
        assert dig(result, "contract", "audit", -1, "reason")

    def test_an_overlap_left_refuses_the_approval_and_names_the_file_and_both_roles(self) -> None:
        result = lifecycle().decide(a_proposed(an_overlapping_draft()), a_decision(), LATER)
        text = " ".join(result["reasons"])
        assert result["result"] == "refused"
        assert "backend/a.py" in text
        assert "Backend Engineer" in text
        assert "Test Engineer" in text
        assert dig(result, "contract", "state") == "Proposed"
        assert dig(result, "contract", "audit", -1, "result") == "refused"

    def test_an_overlap_can_never_be_accepted(self) -> None:
        proposed = a_proposed(an_overlapping_draft())
        subject = dig(proposed, "flags", 0, "subject")
        result = lifecycle().decide(proposed, a_decision(action="accept-gap", subject=subject), LATER)
        assert result["result"] == "refused"
        assert dig(result, "contract", "flags", 0, "accepted") is None
        assert dig(result, "contract", "audit", -1, "result") == "refused"

    def test_an_open_gap_that_is_not_accepted_refuses_the_approval(self) -> None:
        result = lifecycle().decide(a_proposed(a_gap_draft()), a_decision(), LATER)
        assert result["result"] == "refused"
        assert result["reasons"]
        assert dig(result, "contract", "state") == "Proposed"
        assert dig(result, "contract", "audit", -1, "result") == "refused"

    def test_a_version_that_is_not_the_contracts_is_refused(self) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(version=2), LATER)
        assert result["result"] == "refused"
        assert dig(result, "contract", "state") == "Proposed"
        assert dig(result, "contract", "audit", -1, "result") == "refused"

    @pytest.mark.parametrize("state", ["Draft", "Approved", "Refused", "Closed", "Abandoned"])
    def test_a_contract_that_is_not_proposed_cannot_be_decided(self, state: str) -> None:
        contract = a_draft()
        contract["state"] = state
        result = lifecycle().decide(contract, a_decision(), LATER)
        assert result["result"] == "refused"
        assert dig(result, "contract", "state") == state
        assert dig(result, "contract", "audit", -1, "result") == "refused"

    def test_the_approval_label_put_back_refuses_the_approval_and_stops_the_run(self) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(ticket_labels=[APPROVAL_LABEL]), LATER)
        assert result["result"] == "refused"
        assert result["stop_run"] is True
        assert dig(result, "contract", "state") == "Proposed"
        assert dig(result, "contract", "audit", -1, "result") == "refused"

    @pytest.mark.parametrize("status", ["Backlog", "In progress", "In review", "Done", ""])
    def test_a_ticket_that_left_ready_refuses_the_approval_and_stops_the_run(self, status: str) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(ticket_status=status), LATER)
        assert result["result"] == "refused"
        assert result["stop_run"] is True
        assert dig(result, "contract", "audit", -1, "result") == "refused"

    def test_other_labels_do_not_stop_an_approval(self) -> None:
        result = lifecycle().decide(a_proposed(), a_decision(ticket_labels=["phase:P1"]), LATER)
        assert result["result"] == "applied"
