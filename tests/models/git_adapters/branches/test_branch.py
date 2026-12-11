from __future__ import annotations

# Standard library imports
from typing import Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.models.git_adapters.branches.branch import GitBranch
from hscaffold.models.git_adapters.branches.exceptions import (
    SEGitBranchInvalidCommit,
    SEGitBranchInvalidName,
)


class TestGitBranch:
    def test_defaults(self) -> None:
        branch = GitBranch(name="main")
        assert branch.name == "main"
        assert branch.commit is None

    def test_a_missing_name_is_refused(self) -> None:
        with pytest.raises((SEGitBranchInvalidName, ValidationError)):
            GitBranch.model_validate({})

    def test_full_valid_construction(self) -> None:
        branch = GitBranch(name="  feature/x ", commit=" abc123 ")
        assert branch.name == "feature/x"
        assert branch.commit == "abc123"

    def test_none_becomes_the_default(self) -> None:
        assert GitBranch(name="main", commit=None).commit is None
        with pytest.raises(SEGitBranchInvalidName):
            GitBranch.model_validate({"name": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", "", SEGitBranchInvalidName),
            ("name", "   ", SEGitBranchInvalidName),
            ("name", 5, SEGitBranchInvalidName),
            ("name", True, SEGitBranchInvalidName),
            ("commit", "", SEGitBranchInvalidCommit),
            ("commit", "  ", SEGitBranchInvalidCommit),
            ("commit", 5, SEGitBranchInvalidCommit),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: Union[str, int, bool], exception: type) -> None:
        with pytest.raises(exception):
            GitBranch.model_validate({"name": "main", field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            GitBranch.model_validate({"name": "main", "colour": "red"})

    def test_round_trip(self) -> None:
        branch = GitBranch(name="main", commit="abc123")
        dumped = branch.model_dump(mode="json")
        assert dumped == {"name": "main", "commit": "abc123"}
        assert GitBranch.model_validate(dumped) == branch
