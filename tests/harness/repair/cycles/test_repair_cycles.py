from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from tests.harness.repair.cycles.helpers import (
    BACKEND_FILE,
    FRONTEND_FILE,
    TICKET,
    commit_change,
    make_repo,
    read_record,
    reject,
    rejected_repo,
    repair,
    store,
    verification,
    write_contract,
    write_findings,
)


class TestRepairCycles:
    def test_a_rejection_at_cycle_zero_opens_cycle_one(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [BACKEND_FILE])
        code, out = repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        assert code == 0
        assert out["cycle"] == 1
        assert out["assignments"] == {"backend engineer": ["F1"]}
        assert out["unowned"] == []
        assert out["contract_change_requested"] is False

    def test_the_repaired_commit_is_verified_as_cycle_one_and_the_old_record_is_superseded(
        self, tmp_path: Path
    ) -> None:
        repo, contract = rejected_repo(tmp_path, [BACKEND_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        repaired = commit_change(repo, "repaired.txt", "repaired\n")
        verification(repo, "sync", "--ticket", TICKET, "--head", repaired)
        code, out = verification(
            repo, "open", "--ticket", TICKET, "--commit", repaired, "--contract", str(contract), "--cycle", "1"
        )
        assert code == 0
        assert out["cycle"] == 1
        assert read_record(repo, 1)["state"] == "Superseded"
        assert read_record(repo, 2)["candidate_commit"] == repaired

    def test_a_third_rejection_starts_no_cycle_and_escalates_to_the_maintainer(self, tmp_path: Path) -> None:
        repo, contract = rejected_repo(tmp_path, [BACKEND_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        second = commit_change(repo, "second.txt", "second\n")
        reject(repo, contract, second, 1, [BACKEND_FILE])
        repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        third = commit_change(repo, "third.txt", "third\n")
        reject(repo, contract, third, 2, [FRONTEND_FILE])
        code, out = repair(repo, "open", "--ticket", TICKET, "--contract", str(contract))
        assert code == 1
        assert out["to"] == "maintainer"
        assert "cycle" not in out
        assert len(out["verifications"]) == 3
        assert {finding["file"] for finding in out["findings"]} >= {BACKEND_FILE, FRONTEND_FILE}
        assert (store(repo) / "blockers.json").is_file()

    def test_a_blocked_verification_goes_to_the_maintainer_with_no_cycle_used(self, tmp_path: Path) -> None:
        repo = make_repo(tmp_path)
        contract = write_contract(repo, check_command="no-such-tool-xyz")
        commit = commit_change(repo, "candidate.txt", "candidate\n")
        base = ["--ticket", TICKET]
        verification(repo, "open", *base, "--commit", commit, "--contract", str(contract))
        verification(repo, "run", *base, "--contract", str(contract))
        code, out = repair(repo, "open", *base, "--contract", str(contract))
        assert code == 1
        assert out["to"] == "maintainer"
        assert (store(repo) / "blockers.json").is_file()
        _, status = repair(repo, "status", *base)
        assert status.get("cycle", 0) == 0

    def test_a_passed_verification_cannot_open_a_cycle(self, tmp_path: Path) -> None:
        repo = make_repo(tmp_path)
        contract = write_contract(repo)
        commit = commit_change(repo, "candidate.txt", "candidate\n")
        base = ["--ticket", TICKET]
        verification(repo, "open", *base, "--commit", commit, "--contract", str(contract))
        verification(repo, "run", *base, "--contract", str(contract))
        verification(repo, "verdict", *base, "--commit", commit, "--verdict", "PASS")
        code, out = repair(repo, "open", *base, "--contract", str(contract))
        assert code == 1
        assert "refused" in out

    def test_a_repaired_candidate_reached_through_sync_with_no_cycle_escalates_after_cycle_two(
        self, tmp_path: Path
    ) -> None:
        repo, contract = rejected_repo(tmp_path, [BACKEND_FILE])
        base = ["--ticket", TICKET]
        for index in (1, 2):
            repair(repo, "open", *base, "--contract", str(contract))
            repaired = commit_change(repo, f"repaired-{index}.txt", "repaired\n")
            verification(repo, "sync", *base, "--branch", "main", "--contract", str(contract))
            verification(repo, "run", *base, "--contract", str(contract))
            findings = write_findings(repo, [BACKEND_FILE], f"findings-sync-{index}.json")
            verification(
                repo,
                "verdict",
                *base,
                "--commit",
                repaired,
                "--verdict",
                "CHANGES_REQUESTED",
                "--findings",
                str(findings),
            )
            assert read_record(repo, index + 1)["cycle"] == index
        code, out = repair(repo, "open", *base, "--contract", str(contract))
        assert code == 1
        assert out["to"] == "maintainer"
