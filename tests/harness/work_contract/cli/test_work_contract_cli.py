from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.harness.work_contract.cli.helpers import (
    APPROVAL_LABEL,
    LATER,
    NOW,
    a_decision,
    a_graph,
    approved_contract,
    build_args,
    built_contract,
    proposed_contract,
    read_json,
    run,
    ticket_state,
    write_json,
)


class TestWorkContractCli:
    def test_a_full_path_ends_with_the_gate_open(self, tmp_path: Path) -> None:
        contract = approved_contract(tmp_path)
        ticket = write_json(tmp_path / "state.json", ticket_state())
        result = run(tmp_path, "gate", "--contract", str(contract), "--ticket", str(ticket))
        assert result.returncode == 0, result.stderr
        assert read_json(contract)["state"] == "Approved"

    def test_build_writes_a_draft_contract(self, tmp_path: Path) -> None:
        contract = read_json(built_contract(tmp_path))
        assert contract["state"] == "Draft"
        assert contract["version"] == 1
        assert contract["starting_commit"] == "abc1234def"
        assert contract["owner"] == "architect-bot"

    def test_build_writes_the_contract_with_two_space_indent_and_a_newline(self, tmp_path: Path) -> None:
        text = built_contract(tmp_path).read_text(encoding="utf-8")
        assert text.endswith("}\n")
        assert text.startswith('{\n  "')

    def test_build_reads_the_json_block_of_a_plan(self, tmp_path: Path) -> None:
        plan = tmp_path / "PLAN.md"
        plan.write_text(
            "# Plan\n\n**Plan:** Approved\n\n```json\n" + json.dumps(a_graph(), indent=2) + "\n```\n",
            encoding="utf-8",
        )
        out = tmp_path / "contract.json"
        result = run(tmp_path, "build", *build_args(tmp_path, plan, out))
        assert result.returncode == 0, result.stderr
        assert [task["id"] for task in read_json(out)["tasks"]] == ["K01", "K02"]  # type: ignore[index]

    def test_build_with_the_approval_label_writes_no_contract(self, tmp_path: Path) -> None:
        graph = write_json(tmp_path / "graph.json", a_graph())
        out = tmp_path / "contract.json"
        arguments = build_args(tmp_path, graph, out)
        ticket = tmp_path / "ticket.json"
        content = read_json(ticket)
        content["labels"] = [APPROVAL_LABEL]
        write_json(ticket, content)
        result = run(tmp_path, "build", *arguments)
        assert result.returncode == 1
        assert result.stderr.strip() != ""
        assert not out.exists()

    def test_check_passes_on_a_clean_draft(self, tmp_path: Path) -> None:
        contract = built_contract(tmp_path)
        assert run(tmp_path, "check", "--contract", str(contract)).returncode == 0

    def test_check_prints_the_overlap_and_exits_one(self, tmp_path: Path) -> None:
        contract = built_contract(tmp_path)
        content = read_json(contract)
        content["file_ownership"] = {"Backend Engineer": ["src/report.py"], "Test Engineer": ["src/report.py"]}
        write_json(contract, content)
        result = run(tmp_path, "check", "--contract", str(contract))
        assert result.returncode == 1
        assert "src/report.py" in result.stdout + result.stderr

    def test_propose_moves_the_draft_to_proposed_in_place(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        content = read_json(contract)
        assert content["state"] == "Proposed"
        assert content["proposed_on"] == NOW

    def test_propose_on_a_contract_that_is_not_a_draft_exits_one(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        assert run(tmp_path, "propose", "--contract", str(contract)).returncode == 1

    def test_decide_approve_records_the_approval(self, tmp_path: Path) -> None:
        content = read_json(approved_contract(tmp_path))
        approval = content["approval"]
        assert isinstance(approval, dict)
        assert approval["by"] == "maintainer-jo"
        assert approval["version"] == 1
        assert approval["on"] == LATER

    def test_decide_by_a_non_maintainer_exits_one_and_audits_the_attempt(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        decision = write_json(tmp_path / "decision.json", a_decision(actor="intruder", actor_is_maintainer=False))
        result = run(tmp_path, "decide", "--contract", str(contract), "--decision", str(decision), now=LATER)
        assert result.returncode == 1
        content = read_json(contract)
        assert content["state"] == "Proposed"
        audit = content["audit"]
        assert isinstance(audit, list)
        assert audit[-1]["actor"] == "intruder"
        assert audit[-1]["result"] == "refused"

    def test_decide_with_the_label_back_exits_three(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        decision = write_json(tmp_path / "decision.json", a_decision(ticket_labels=[APPROVAL_LABEL]))
        result = run(tmp_path, "decide", "--contract", str(contract), "--decision", str(decision), now=LATER)
        assert result.returncode == 3
        assert read_json(contract)["state"] == "Proposed"

    def test_decide_with_a_wrong_version_exits_one(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        decision = write_json(tmp_path / "decision.json", a_decision(version=7))
        result = run(tmp_path, "decide", "--contract", str(contract), "--decision", str(decision), now=LATER)
        assert result.returncode == 1

    def test_decide_revise_sends_the_contract_back_to_draft(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        decision = write_json(tmp_path / "decision.json", a_decision(action="revise", comment="Split K02."))
        result = run(tmp_path, "decide", "--contract", str(contract), "--decision", str(decision), now=LATER)
        assert result.returncode == 0, result.stderr
        assert read_json(contract)["state"] == "Draft"

    def test_decide_refuse_closes_the_contract_as_refused(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        decision = write_json(tmp_path / "decision.json", a_decision(action="refuse", comment="Not now."))
        result = run(tmp_path, "decide", "--contract", str(contract), "--decision", str(decision), now=LATER)
        assert result.returncode == 0, result.stderr
        assert read_json(contract)["state"] == "Refused"

    def test_gate_on_a_proposed_contract_exits_one_with_a_reason(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        ticket = write_json(tmp_path / "state.json", ticket_state())
        result = run(tmp_path, "gate", "--contract", str(contract), "--ticket", str(ticket))
        assert result.returncode == 1
        assert (result.stdout + result.stderr).strip() != ""

    @pytest.mark.parametrize(
        ("labels", "status"),
        [([APPROVAL_LABEL], "Ready"), ([], "Backlog")],
    )
    def test_gate_stays_closed_while_the_ticket_is_not_ready_for_the_team(
        self, tmp_path: Path, labels: List[str], status: str
    ) -> None:
        contract = approved_contract(tmp_path)
        ticket = write_json(tmp_path / "state.json", ticket_state(labels, status))
        result = run(tmp_path, "gate", "--contract", str(contract), "--ticket", str(ticket))
        assert result.returncode == 1

    def test_a_change_after_the_approval_closes_the_gate_until_a_new_approval(self, tmp_path: Path) -> None:
        contract = approved_contract(tmp_path)
        ticket = write_json(tmp_path / "state.json", ticket_state())
        revised = read_json(contract)
        revised["acceptance_criteria"][0]["text"] = "The report lists every open order."  # type: ignore[index]
        revised_file = write_json(tmp_path / "revised.json", revised)
        changed = run(
            tmp_path,
            "change",
            "--contract",
            str(contract),
            "--revised",
            str(revised_file),
            "--actor-role",
            "Architect",
            now=LATER,
        )
        assert changed.returncode == 0, changed.stderr
        content = read_json(contract)
        assert content["state"] == "Draft"
        assert content["version"] == 2
        assert content["approval"] is None
        assert run(tmp_path, "gate", "--contract", str(contract), "--ticket", str(ticket)).returncode == 1

        assert run(tmp_path, "propose", "--contract", str(contract)).returncode == 0
        decision = write_json(tmp_path / "decision.json", a_decision(version=2))
        decided = run(tmp_path, "decide", "--contract", str(contract), "--decision", str(decision), now=LATER)
        assert decided.returncode == 0, decided.stderr
        assert run(tmp_path, "gate", "--contract", str(contract), "--ticket", str(ticket)).returncode == 0

    def test_a_change_by_another_role_than_the_architect_exits_one(self, tmp_path: Path) -> None:
        contract = approved_contract(tmp_path)
        revised = read_json(contract)
        revised["acceptance_criteria"][0]["text"] = "Something else."  # type: ignore[index]
        revised_file = write_json(tmp_path / "revised.json", revised)
        result = run(
            tmp_path,
            "change",
            "--contract",
            str(contract),
            "--revised",
            str(revised_file),
            "--actor-role",
            "Backend Engineer",
            now=LATER,
        )
        assert result.returncode == 1
        assert read_json(contract)["state"] == "Approved"

    def test_a_contract_edited_by_hand_after_the_approval_closes_the_gate(self, tmp_path: Path) -> None:
        contract = approved_contract(tmp_path)
        content = read_json(contract)
        content["required_checks"] = ["true"]
        write_json(contract, content)
        ticket = write_json(tmp_path / "state.json", ticket_state())
        assert run(tmp_path, "gate", "--contract", str(contract), "--ticket", str(ticket)).returncode == 1

    def test_render_prints_the_markdown_with_the_marker(self, tmp_path: Path) -> None:
        contract = proposed_contract(tmp_path)
        result = run(tmp_path, "render", "--contract", str(contract))
        assert result.returncode == 0, result.stderr
        assert "<!-- work-contract" in result.stdout
        assert "Proposed" in result.stdout

    @pytest.mark.parametrize(
        "arguments",
        [
            [],
            ["unknown"],
            ["build"],
            ["check"],
            ["propose"],
            ["decide", "--contract", "contract.json"],
            ["change", "--contract", "contract.json"],
            ["gate", "--contract", "contract.json"],
            ["render"],
        ],
    )
    def test_usage_errors_exit_two(self, tmp_path: Path, arguments: List[str]) -> None:
        result = run(tmp_path, *arguments, now=NOW) if arguments else run(tmp_path, "", now=None)
        assert result.returncode == 2
        assert "usage" in result.stderr.lower()
