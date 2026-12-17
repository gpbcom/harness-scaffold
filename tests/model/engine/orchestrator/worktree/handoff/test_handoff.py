from __future__ import annotations

# Standard library imports
import json
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.engine.orchestrator.worktree.handoff.enums import HandoffStatus
from hscaffold.model.engine.orchestrator.worktree.handoff.exception import (
    SEHandoffBlockedWithoutBlockers,
    SEHandoffInvalidAssumptions,
    SEHandoffInvalidBaseTree,
    SEHandoffInvalidBlockedBy,
    SEHandoffInvalidFiles,
    SEHandoffInvalidPatch,
    SEHandoffInvalidStatus,
    SEHandoffInvalidTask,
    SEInvalidHandoffException,
)
from hscaffold.model.engine.orchestrator.worktree.handoff.handoff import Handoff

TREE = "a" * 40
TREE_64 = "b" * 64


def valid(**overrides: Union[JsonValue, List[str]]) -> Dict[str, Union[JsonValue, List[str]]]:
    data: Dict[str, Union[JsonValue, List[str]]] = {
        "task": "K03",
        "base-tree": TREE,
        "patch": "pending/K03.patch",
        "files": ["src/a.py", "tests/b.py"],
        "status": "done",
    }
    data.update(overrides)
    return data


class TestHandoff:
    def test_defaults(self) -> None:
        handoff = Handoff.model_validate(valid(files=[]))
        assert handoff.blocked_by == []
        assert handoff.assumptions == []
        assert handoff.files == []

    def test_full_valid_construction(self) -> None:
        handoff = Handoff.model_validate(
            valid(
                status=HandoffStatus.BLOCKED,
                **{"blocked-by": ["tests/x.py: fix the import"], "assumptions": ["a1", "a2"]},
            )
        )
        assert handoff.task == "K03"
        assert handoff.base_tree == TREE
        assert handoff.patch == "pending/K03.patch"
        assert handoff.files == ["src/a.py", "tests/b.py"]
        assert handoff.status is HandoffStatus.BLOCKED
        assert handoff.blocked_by == ["tests/x.py: fix the import"]
        assert handoff.assumptions == ["a1", "a2"]

    @pytest.mark.parametrize("field", ["blocked-by", "assumptions"])
    def test_none_becomes_the_default(self, field: str) -> None:
        handoff = Handoff.model_validate(valid(**{field: None}))
        assert handoff.blocked_by == []
        assert handoff.assumptions == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("task", None, SEHandoffInvalidTask),
            ("task", 3, SEHandoffInvalidTask),
            ("task", True, SEHandoffInvalidTask),
            ("task", "", SEHandoffInvalidTask),
            ("task", "-K03", SEHandoffInvalidTask),
            ("task", "K 03", SEHandoffInvalidTask),
            ("base-tree", None, SEHandoffInvalidBaseTree),
            ("base-tree", 12, SEHandoffInvalidBaseTree),
            ("base-tree", True, SEHandoffInvalidBaseTree),
            ("base-tree", "abc", SEHandoffInvalidBaseTree),
            ("base-tree", "z" * 40, SEHandoffInvalidBaseTree),
            ("base-tree", "a" * 41, SEHandoffInvalidBaseTree),
            ("patch", None, SEHandoffInvalidPatch),
            ("patch", 1, SEHandoffInvalidPatch),
            ("patch", "", SEHandoffInvalidPatch),
            ("patch", "pending/K03.diff", SEHandoffInvalidPatch),
            ("patch", "/pending/K03.patch", SEHandoffInvalidPatch),
            ("patch", "../K03.patch", SEHandoffInvalidPatch),
            ("patch", "pending\\K03.patch", SEHandoffInvalidPatch),
            ("files", None, SEHandoffInvalidFiles),
            ("files", "src/a.py", SEHandoffInvalidFiles),
            ("files", [1], SEHandoffInvalidFiles),
            ("files", [""], SEHandoffInvalidFiles),
            ("files", ["/etc/passwd"], SEHandoffInvalidFiles),
            ("files", ["a/../b.py"], SEHandoffInvalidFiles),
            ("files", ["a\\b.py"], SEHandoffInvalidFiles),
            ("files", ["a.py", "a.py"], SEHandoffInvalidFiles),
            ("status", None, SEHandoffInvalidStatus),
            ("status", "skipped", SEHandoffInvalidStatus),
            ("status", 1, SEHandoffInvalidStatus),
            ("blocked-by", "text", SEHandoffInvalidBlockedBy),
            ("blocked-by", [""], SEHandoffInvalidBlockedBy),
            ("blocked-by", [3], SEHandoffInvalidBlockedBy),
            ("assumptions", "text", SEHandoffInvalidAssumptions),
            ("assumptions", ["  "], SEHandoffInvalidAssumptions),
            ("assumptions", [True], SEHandoffInvalidAssumptions),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidHandoffException]) -> None:
        with pytest.raises(exception):
            Handoff.model_validate(valid(**{field: value}))

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError, match="colour"):
            Handoff.model_validate(valid(colour="red"))

    def test_round_trip(self) -> None:
        handoff = Handoff.model_validate(valid(**{"blocked-by": ["x: y"], "assumptions": ["a"]}))
        assert Handoff.model_validate_json(handoff.model_dump_json()) == handoff
        assert Handoff.model_validate(handoff.model_dump()) == handoff

    @pytest.mark.parametrize("status", ["blocked", HandoffStatus.BLOCKED])
    @pytest.mark.parametrize("blockers", [None, []])
    def test_a_blocked_handoff_without_blocked_by_is_refused(self, status: JsonValue, blockers: JsonValue) -> None:
        with pytest.raises(SEHandoffBlockedWithoutBlockers):
            Handoff.model_validate(valid(status=status, **{"blocked-by": blockers}))

    @pytest.mark.parametrize("status", ["done", "failed"])
    def test_a_handoff_that_is_not_blocked_needs_no_blocked_by(self, status: str) -> None:
        assert Handoff.model_validate(valid(status=status)).blocked_by == []

    def test_the_dump_uses_kebab_case_keys(self) -> None:
        handoff = Handoff.model_validate(valid(status="blocked", **{"blocked-by": ["x: y"]}))
        dumped = json.loads(handoff.model_dump_json())
        assert dumped["base-tree"] == TREE
        assert dumped["blocked-by"] == ["x: y"]
        assert dumped["status"] == "blocked"
        assert "base_tree" not in dumped
        assert "blocked_by" not in dumped

    def test_python_names_are_accepted_on_input(self) -> None:
        handoff = Handoff(
            task="K03",
            base_tree=TREE_64,
            patch="pending/K03.patch",
            files=[],
            status=HandoffStatus.DONE,
            blocked_by=["x"],
        )
        assert handoff.base_tree == TREE_64
        assert handoff.blocked_by == ["x"]

    def test_a_git_object_id_is_lower_cased_and_stripped(self) -> None:
        assert Handoff.model_validate(valid(**{"base-tree": f"  {'A' * 40} "})).base_tree == TREE

    def test_files_keep_their_given_order(self) -> None:
        files: List[str] = ["z.py", "a.py", "m/b.py"]
        assert Handoff.model_validate(valid(files=files)).files == files

    def test_the_model_is_frozen(self) -> None:
        handoff = Handoff.model_validate(valid())
        with pytest.raises(ValidationError):
            handoff.task = "K04"

    def test_every_handoff_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEInvalidHandoffException, SEInvalidModelException)
        assert issubclass(SEHandoffBlockedWithoutBlockers, SEInvalidHandoffException)
