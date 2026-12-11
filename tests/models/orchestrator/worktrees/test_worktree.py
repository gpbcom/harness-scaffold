from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, Type, Union

# Third-party imports
import pytest
from pydantic import ValidationError

# First-party imports
from hscaffold.models.orchestrator.worktrees.exceptions import (
    SEInvalidWorktreeException,
    SEWorktreeInvalidBaseTree,
    SEWorktreeInvalidPath,
    SEWorktreeInvalidStartCommit,
    SEWorktreeInvalidTask,
    SEWorktreeInvalidTicket,
)
from hscaffold.models.orchestrator.worktrees.worktree import Worktree

SHA1 = "a" * 40
SHA256 = "0123456789abcdef" * 4


def valid_fields() -> Dict[str, Union[str, Path, bool, int, None]]:
    return {
        "ticket": "T5.03",
        "task": "K01",
        "path": "/work/trees/k01",
        "start_commit": SHA1,
        "base_tree": SHA256,
    }


FIELD_EXCEPTIONS = [
    ("ticket", SEWorktreeInvalidTicket),
    ("task", SEWorktreeInvalidTask),
    ("path", SEWorktreeInvalidPath),
    ("start_commit", SEWorktreeInvalidStartCommit),
    ("base_tree", SEWorktreeInvalidBaseTree),
]


class TestWorktree:
    def test_defaults(self) -> None:
        worktree = Worktree.model_validate(valid_fields())

        assert worktree.ticket == "T5.03"
        assert worktree.task == "K01"
        assert worktree.path == Path("/work/trees/k01")
        assert worktree.start_commit == SHA1
        assert worktree.base_tree == SHA256

    def test_full_valid_construction(self) -> None:
        worktree = Worktree(
            ticket="T5.03",
            task="K-01_a.b",
            path=Path("/work/trees/k01"),
            start_commit="  " + "ABCDEF0123" * 4 + "  ",
            base_tree=SHA1,
        )

        assert worktree.task == "K-01_a.b"
        assert isinstance(worktree.path, Path)
        assert worktree.start_commit == "abcdef0123" * 4

    @pytest.mark.parametrize(("field", "exception"), FIELD_EXCEPTIONS)
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidWorktreeException]) -> None:
        fields = valid_fields()
        fields[field] = None

        with pytest.raises(exception):
            Worktree.model_validate(fields)

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("ticket", "T5 03", SEWorktreeInvalidTicket),
            ("ticket", "T5/03", SEWorktreeInvalidTicket),
            ("ticket", "", SEWorktreeInvalidTicket),
            ("ticket", ".hidden", SEWorktreeInvalidTicket),
            ("ticket", True, SEWorktreeInvalidTicket),
            ("task", "K 01", SEWorktreeInvalidTask),
            ("task", "K/01", SEWorktreeInvalidTask),
            ("task", "-K01", SEWorktreeInvalidTask),
            ("task", 7, SEWorktreeInvalidTask),
            ("path", "relative/path", SEWorktreeInvalidPath),
            ("path", Path("relative"), SEWorktreeInvalidPath),
            ("path", "", SEWorktreeInvalidPath),
            ("path", 5, SEWorktreeInvalidPath),
            ("path", True, SEWorktreeInvalidPath),
            ("start_commit", "a" * 39, SEWorktreeInvalidStartCommit),
            ("start_commit", "a" * 41, SEWorktreeInvalidStartCommit),
            ("start_commit", "g" * 40, SEWorktreeInvalidStartCommit),
            ("start_commit", True, SEWorktreeInvalidStartCommit),
            ("base_tree", "b" * 63, SEWorktreeInvalidBaseTree),
            ("base_tree", "z" * 64, SEWorktreeInvalidBaseTree),
            ("base_tree", "", SEWorktreeInvalidBaseTree),
            ("base_tree", 12, SEWorktreeInvalidBaseTree),
        ],
    )
    def test_rejects_bad_values(
        self, field: str, value: Union[str, int, bool, Path], exception: Type[SEInvalidWorktreeException]
    ) -> None:
        fields = valid_fields()
        fields[field] = value

        with pytest.raises(exception):
            Worktree.model_validate(fields)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Worktree.model_validate({**valid_fields(), "branch": "main"})

    def test_round_trip(self) -> None:
        worktree = Worktree.model_validate(valid_fields())

        assert Worktree.model_validate(worktree.model_dump(by_alias=True)) == worktree
        assert Worktree.model_validate_json(worktree.model_dump_json()) == worktree

    def test_the_keys_are_kebab_case_on_input(self) -> None:
        worktree = Worktree.model_validate(
            {
                "ticket": "T5.03",
                "task": "K01",
                "path": "/work/trees/k01",
                "start-commit": SHA1,
                "base-tree": SHA256,
            }
        )

        assert worktree.start_commit == SHA1
        assert worktree.base_tree == SHA256

    def test_the_keys_are_kebab_case_in_the_dump_by_alias(self) -> None:
        dumped = Worktree.model_validate(valid_fields()).model_dump(by_alias=True)

        assert "start-commit" in dumped
        assert "base-tree" in dumped
        assert "start_commit" not in dumped
        assert "base_tree" not in dumped

    def test_the_keys_are_kebab_case_in_the_json_dump(self) -> None:
        dumped = json.loads(Worktree.model_validate(valid_fields()).model_dump_json())

        assert dumped["start-commit"] == SHA1
        assert dumped["base-tree"] == SHA256
        assert dumped["path"] == "/work/trees/k01"

    def test_construction_by_field_name_equals_construction_by_key(self) -> None:
        by_name = Worktree.model_validate(valid_fields())
        by_key = Worktree.model_validate(
            {
                "ticket": "T5.03",
                "task": "K01",
                "path": "/work/trees/k01",
                "start-commit": SHA1,
                "base-tree": SHA256,
            }
        )

        assert by_name == by_key

    def test_a_worktree_is_frozen(self) -> None:
        worktree = Worktree.model_validate(valid_fields())

        with pytest.raises(ValidationError):
            worktree.task = "K02"
