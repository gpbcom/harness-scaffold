from __future__ import annotations

# Standard library imports
from copy import deepcopy

# Third-party imports
import pytest

# First-party imports
from tests.harness.work_contract.lifecycle.helpers import (
    APPROVAL_LABEL,
    a_draft,
    a_proposed,
    an_approved,
    dig,
    lifecycle,
)


class TestContractGate:
    def test_an_approved_contract_of_a_ready_ticket_may_start(self) -> None:
        gate = lifecycle().gate(an_approved(), [], "Ready")
        assert gate == {"may_start": True, "reasons": []}

    def test_a_draft_contract_may_not_start(self) -> None:
        gate = lifecycle().gate(a_draft(), [], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    def test_a_proposed_contract_may_not_start(self) -> None:
        gate = lifecycle().gate(a_proposed(), [], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    @pytest.mark.parametrize("state", ["Refused", "Closed", "Abandoned"])
    def test_a_contract_in_an_end_state_may_not_start(self, state: str) -> None:
        contract = an_approved()
        contract["state"] = state
        gate = lifecycle().gate(contract, [], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    def test_an_approved_contract_edited_by_hand_may_not_start(self) -> None:
        contract = an_approved()
        tasks = dig(contract, "tasks")
        assert isinstance(tasks, list)
        assert isinstance(tasks[1], dict)
        tasks[1]["title"] = "Build A and B"
        gate = lifecycle().gate(contract, [], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    def test_an_approved_contract_changed_back_to_draft_may_not_start(self) -> None:
        contract = an_approved()
        contract["state"] = "Draft"
        gate = lifecycle().gate(contract, [], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    def test_an_approval_of_another_version_may_not_start(self) -> None:
        contract = an_approved()
        approval = dig(contract, "approval")
        assert isinstance(approval, dict)
        approval["version"] = 0
        gate = lifecycle().gate(contract, [], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    def test_an_approved_contract_without_an_approval_record_may_not_start(self) -> None:
        contract = an_approved()
        contract["approval"] = None
        gate = lifecycle().gate(contract, [], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    def test_the_approval_label_back_on_the_ticket_stops_the_start(self) -> None:
        gate = lifecycle().gate(an_approved(), [APPROVAL_LABEL], "Ready")
        assert gate["may_start"] is False
        assert gate["reasons"]

    @pytest.mark.parametrize("status", ["Backlog", "In progress", "In review", "Done", ""])
    def test_a_ticket_that_is_not_ready_stops_the_start(self, status: str) -> None:
        gate = lifecycle().gate(an_approved(), [], status)
        assert gate["may_start"] is False
        assert gate["reasons"]

    def test_other_labels_do_not_stop_the_start(self) -> None:
        assert lifecycle().gate(an_approved(), ["phase:P1"], "Ready")["may_start"] is True

    def test_the_gate_leaves_the_contract_untouched(self) -> None:
        contract = an_approved()
        before = deepcopy(contract)
        lifecycle().gate(contract, [APPROVAL_LABEL], "Backlog")
        assert contract == before
