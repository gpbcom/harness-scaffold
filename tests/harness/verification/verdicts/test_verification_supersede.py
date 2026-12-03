"""An approval belongs to one commit: a new commit supersedes the record of the old one (BR-F25-27)."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from tests.harness.verification.verdicts.helpers import (
    BRANCH,
    TICKET,
    a_checked_record,
    commit_files,
    git,
    records,
    verification,
)


class TestVerificationSupersede:
    def test_a_passed_record_is_superseded_by_a_new_commit_and_a_new_record_opens(self, tmp_path: Path) -> None:
        repo, candidate, contract = a_checked_record(tmp_path)
        verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")
        new_head = commit_files(repo, {"more.txt": "more\n"}, "a new commit")

        code, _ = verification(repo, "sync", "--ticket", TICKET, "--branch", BRANCH, "--contract", str(contract))

        assert code == 0
        stored: List[JsonTypes.Object] = records(repo)
        assert [record["state"] for record in stored] == ["Superseded", "Running"]
        assert stored[0]["candidate_commit"] == candidate
        assert stored[1]["candidate_commit"] == new_head
        assert stored[1]["cycle"] == stored[0]["cycle"]

    def test_the_superseded_record_keeps_its_checks_as_history(self, tmp_path: Path) -> None:
        repo, candidate, contract = a_checked_record(tmp_path)
        verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")
        before = records(repo)[0]["checks"]
        commit_files(repo, {"more.txt": "more\n"}, "a new commit")

        verification(repo, "sync", "--ticket", TICKET, "--branch", BRANCH, "--contract", str(contract))

        after = records(repo)[0]
        assert after["checks"] == before
        assert after["checks"]
        assert after["verdict"] == "PASS"

    def test_a_head_given_by_its_identifier_supersedes_too(self, tmp_path: Path) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)
        verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")
        new_head = commit_files(repo, {"more.txt": "more\n"}, "a new commit")

        code, _ = verification(repo, "sync", "--ticket", TICKET, "--head", new_head)

        assert code == 0
        assert [record["state"] for record in records(repo)] == ["Superseded"]

    def test_sync_without_a_contract_opens_no_new_record(self, tmp_path: Path) -> None:
        repo, candidate, _ = a_checked_record(tmp_path)
        verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")
        commit_files(repo, {"more.txt": "more\n"}, "a new commit")

        verification(repo, "sync", "--ticket", TICKET, "--branch", BRANCH)

        assert len(records(repo)) == 1

    @pytest.mark.parametrize("argument", ["--head", "--branch"])
    def test_sync_with_the_same_head_leaves_the_record_passed(self, tmp_path: Path, argument: str) -> None:
        repo, candidate, contract = a_checked_record(tmp_path)
        verification(repo, "verdict", "--ticket", TICKET, "--commit", candidate, "--verdict", "PASS")
        value = git(repo, "rev-parse", "HEAD") if argument == "--head" else BRANCH

        code, _ = verification(repo, "sync", "--ticket", TICKET, argument, value, "--contract", str(contract))

        assert code == 0
        assert [record["state"] for record in records(repo)] == ["Passed"]

    def test_a_changes_requested_record_is_superseded_when_the_repaired_commit_is_next(self, tmp_path: Path) -> None:
        repo, candidate, contract = a_checked_record(tmp_path, commands={"unit": "exit 1"})
        assert records(repo)[0]["state"] == "Changes requested"
        repaired = commit_files(repo, {"work.txt": "repaired\n"}, "the repair")

        code, _ = verification(repo, "sync", "--ticket", TICKET, "--branch", BRANCH, "--contract", str(contract))

        assert code == 0
        stored = records(repo)
        assert [record["state"] for record in stored] == ["Superseded", "Running"]
        assert stored[0]["candidate_commit"] == candidate
        assert stored[1]["candidate_commit"] == repaired
