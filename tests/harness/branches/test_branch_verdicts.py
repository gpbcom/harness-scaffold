from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.github.branches.branch_judge import BranchJudge
from bootstrap_harness.github.branches.models.branch_kind import BranchKind
from bootstrap_harness.github.branches.models.branch_verdict import BranchVerdict


class TestBranchVerdicts:
    @pytest.mark.parametrize(
        ("kind", "deletable"),
        [
            (BranchKind.MERGED, True),
            (BranchKind.INTEGRATED, True),
            (BranchKind.SUPERSEDED, True),
            (BranchKind.LIVE, False),
            (BranchKind.OPEN, False),
            (BranchKind.PROTECTED, False),
        ],
    )
    def test_only_a_merged_integrated_or_superseded_verdict_is_deletable(
        self, kind: BranchKind, deletable: bool
    ) -> None:
        assert BranchVerdict("feature/x", kind, "why").deletable is deletable

    def test_the_label_names_the_folder_the_remote_branch_or_the_local_branch(self, tmp_path: Path) -> None:
        assert BranchVerdict("a", BranchKind.LIVE, "r", folder=tmp_path).label == str(tmp_path)
        assert BranchVerdict("a", BranchKind.LIVE, "r", remote=True).label == "origin/a"
        assert BranchVerdict("a", BranchKind.LIVE, "r").label == "a"

    @pytest.mark.parametrize(
        ("branch", "ticket"),
        [("feature/T1.05", "T1.05"), ("ticket/T10.12", "T10.12"), ("feature/tickets", ""), ("feature/T1.5", "")],
    )
    def test_the_ticket_of_a_branch_is_read_from_its_name(self, branch: str, ticket: str) -> None:
        assert BranchJudge().ticket_of_branch(branch) == ticket
