from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.branch.worktree.exception import (
    SEBranchWorktreeInvalidBranch,
    SEBranchWorktreeInvalidPath,
    SEInvalidBranchWorktreeException,
)
from hscaffold.model.module.board.branch.worktree.worktree import BranchWorktree


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"branch": "feature/billing", "path": "/work/linked tree é"}
    data.update(changes)
    return data


class TestBranchWorktree:
    def test_defaults(self) -> None:
        assert all(field.is_required() for field in BranchWorktree.model_fields.values())

    def test_full_valid_construction(self) -> None:
        worktree = BranchWorktree.model_validate(a_data(branch=" feature/billing "))

        assert worktree.branch == "feature/billing"
        assert worktree.path == Path("/work/linked tree é")

    def test_a_path_is_accepted_as_it_is(self, tmp_path: Path) -> None:
        assert BranchWorktree(branch="feature", path=tmp_path).path == tmp_path

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("branch", SEBranchWorktreeInvalidBranch), ("path", SEBranchWorktreeInvalidPath)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            BranchWorktree.model_validate(a_data(**{field: None}))

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("branch", None, SEBranchWorktreeInvalidBranch),
            ("branch", "", SEBranchWorktreeInvalidBranch),
            ("branch", "   ", SEBranchWorktreeInvalidBranch),
            ("branch", 5, SEBranchWorktreeInvalidBranch),
            ("branch", True, SEBranchWorktreeInvalidBranch),
            ("path", None, SEBranchWorktreeInvalidPath),
            ("path", "", SEBranchWorktreeInvalidPath),
            ("path", "   ", SEBranchWorktreeInvalidPath),
            ("path", 5, SEBranchWorktreeInvalidPath),
            ("path", True, SEBranchWorktreeInvalidPath),
            ("path", "relative/tree", SEBranchWorktreeInvalidPath),
            ("path", Path("relative/tree"), SEBranchWorktreeInvalidPath),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            BranchWorktree.model_validate(a_data(**{field: value}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BranchWorktree.model_validate(a_data(colour="red"))

    def test_the_model_is_frozen(self) -> None:
        worktree = BranchWorktree.model_validate(a_data())

        with pytest.raises(ValidationError):
            worktree.branch = "main"

    @pytest.mark.parametrize("exception", [SEBranchWorktreeInvalidBranch, SEBranchWorktreeInvalidPath])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidBranchWorktreeException)
        assert issubclass(SEInvalidBranchWorktreeException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        worktree = BranchWorktree(branch="feature/billing", path=Path("/work/tree"))

        assert BranchWorktree.model_validate(worktree.model_dump()) == worktree
        assert BranchWorktree.model_validate_json(worktree.model_dump_json()) == worktree
