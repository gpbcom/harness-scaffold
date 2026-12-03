from __future__ import annotations

# Standard library imports
import hashlib
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.work_contract.cli.helpers import (
    APPROVAL_LABEL,
    LATER,
    a_decision,
    approved_contract,
    proposed_contract,
    read_json,
    run,
    ticket_state,
    write_json,
)


class TestWorkContractJson:
    def answer(self, tmp_path: Path, command: str, *args: str, now: bool = False) -> JsonTypes.Object:
        result = run(tmp_path, command, *args, now=LATER if now else None)
        assert result.returncode == 0, result.stderr
        lines = result.stdout.splitlines()
        assert len(lines) == 1
        loaded = json.loads(lines[0])
        assert isinstance(loaded, dict)
        return loaded

    def test_terms_names_the_marker_the_label_the_ready_status_and_the_approved_state(self, tmp_path: Path) -> None:
        assert self.answer(tmp_path, "terms") == {
            "marker": "<!-- work-contract",
            "approval_label": APPROVAL_LABEL,
            "ready": "Ready",
            "approved": "Approved",
        }

    def test_digest_is_the_one_the_approval_records(self, tmp_path: Path) -> None:
        contract = approved_contract(tmp_path)
        approval = read_json(contract)["approval"]
        assert isinstance(approval, dict)
        assert self.answer(tmp_path, "digest", "--contract", str(contract)) == {"digest": approval["digest"]}

    def test_digest_covers_the_content_fields_only(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        before = self.answer(tmp_path, "digest", "--contract", str(contract))["digest"]
        content = read_json(contract)
        content["audit"] = [{"actor": "someone"}]
        write_json(contract, content)
        assert self.answer(tmp_path, "digest", "--contract", str(contract))["digest"] == before
        assert isinstance(before, str)
        assert len(before) == len(hashlib.sha256().hexdigest())

    def test_read_gives_back_the_contract_a_rendered_comment_holds(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        rendered = run(tmp_path, "render", "--contract", str(contract), now=None)
        assert rendered.returncode == 0, rendered.stderr
        body = tmp_path / "comment.md"
        body.write_text("A maintainer's words.\n\n" + rendered.stdout, encoding="utf-8")
        assert self.answer(tmp_path, "read", "--body", str(body)) == {"contract": read_json(contract)}

    @pytest.mark.parametrize(
        "text",
        ["No contract here.", "<!-- work-contract\n{not json\n-->", "<!-- work-contract\n[1, 2]\n-->"],
        ids=["no marker", "broken json", "not an object"],
    )
    def test_read_gives_null_for_a_comment_without_a_readable_contract(self, tmp_path: Path, text: str) -> None:
        body = tmp_path / "comment.md"
        body.write_text(text, encoding="utf-8")
        assert self.answer(tmp_path, "read", "--body", str(body)) == {"contract": None}

    def test_read_of_a_missing_file_exits_one_with_a_reason(self, tmp_path: Path) -> None:
        result = run(tmp_path, "read", "--body", str(tmp_path / "missing.md"), now=None)
        assert result.returncode == 1
        assert result.stdout == ""
        assert "missing.md" in result.stderr

    def test_outcome_of_an_approval_is_applied_and_writes_nothing(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        before = contract.read_text(encoding="utf-8")
        decision = write_json(tmp_path / "decision.json", a_decision())
        answer = self.answer(tmp_path, "outcome", "--contract", str(contract), "--decision", str(decision), now=True)
        assert answer["result"] == "applied"
        assert answer["stop_run"] is False
        assert answer["reasons"] == []
        updated = answer["contract"]
        assert isinstance(updated, dict)
        assert updated["state"] == "Approved"
        assert contract.read_text(encoding="utf-8") == before

    def test_outcome_with_the_label_back_is_refused_and_stops_the_run(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        decision = write_json(tmp_path / "decision.json", a_decision(ticket_labels=[APPROVAL_LABEL]))
        answer = self.answer(tmp_path, "outcome", "--contract", str(contract), "--decision", str(decision), now=True)
        assert answer["result"] == "refused"
        assert answer["stop_run"] is True
        reasons = answer["reasons"]
        assert isinstance(reasons, list)
        assert any(APPROVAL_LABEL in str(reason) for reason in reasons)
        updated = answer["contract"]
        assert isinstance(updated, dict)
        assert updated["state"] == "Proposed"

    def test_verdict_on_an_approved_contract_of_a_ready_ticket_may_start(self, tmp_path: Path) -> None:
        contract = approved_contract(tmp_path)
        ticket = write_json(tmp_path / "state.json", ticket_state())
        answer = self.answer(tmp_path, "verdict", "--contract", str(contract), "--ticket", str(ticket))
        assert answer == {"may_start": True, "reasons": []}

    def test_verdict_on_a_proposed_contract_gives_its_reasons(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        ticket = write_json(tmp_path / "state.json", ticket_state(status="Backlog"))
        answer = self.answer(tmp_path, "verdict", "--contract", str(contract), "--ticket", str(ticket))
        assert answer["may_start"] is False
        reasons = answer["reasons"]
        assert isinstance(reasons, list)
        assert len(reasons) >= 2
