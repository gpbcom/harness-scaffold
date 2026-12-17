from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.lifecycle.change.change import FileChange
from hscaffold.model.module.lifecycle.change.enums import ChangeKind
from hscaffold.model.module.lifecycle.change.exception import (
    SEFileChangeInvalidKind,
    SEFileChangeInvalidPath,
    SEFileChangeInvalidReason,
    SEInvalidFileChangeException,
)


class TestFileChange:
    def test_defaults(self) -> None:
        change = FileChange(path="a.md", kind=ChangeKind.ADDED)

        assert change.path == "a.md"
        assert change.kind == ChangeKind.ADDED
        assert change.reason is None

    def test_full_valid_construction(self) -> None:
        change = FileChange.model_validate(
            {"path": "  .claude/skills/x.md ", "kind": " drifted ", "reason": "  edited by hand \n"}
        )

        assert change.path == ".claude/skills/x.md"
        assert change.kind == ChangeKind.DRIFTED
        assert change.reason == "edited by hand"

    def test_none_becomes_the_default(self) -> None:
        change = FileChange.model_validate({"path": "a.md", "kind": "added", "reason": None})

        assert change.reason is None

    @pytest.mark.parametrize("kind", list(ChangeKind))
    def test_every_kind_is_accepted_by_member_and_by_value(self, kind: ChangeKind) -> None:
        assert FileChange(path="a.md", kind=kind).kind == kind
        assert FileChange.model_validate({"path": "a.md", "kind": kind.value}).kind == kind

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", "", SEFileChangeInvalidPath),
            ("path", "   ", SEFileChangeInvalidPath),
            ("path", "/etc/a.md", SEFileChangeInvalidPath),
            ("path", "a\\b.md", SEFileChangeInvalidPath),
            ("path", "C:/a.md", SEFileChangeInvalidPath),
            ("path", "a//b.md", SEFileChangeInvalidPath),
            ("path", "./a.md", SEFileChangeInvalidPath),
            ("path", "a/./b.md", SEFileChangeInvalidPath),
            ("path", "../a.md", SEFileChangeInvalidPath),
            ("path", "a/../b.md", SEFileChangeInvalidPath),
            ("path", 5, SEFileChangeInvalidPath),
            ("path", None, SEFileChangeInvalidPath),
            ("kind", "unknown", SEFileChangeInvalidKind),
            ("kind", "", SEFileChangeInvalidKind),
            ("kind", 5, SEFileChangeInvalidKind),
            ("kind", None, SEFileChangeInvalidKind),
            ("reason", "", SEFileChangeInvalidReason),
            ("reason", "   ", SEFileChangeInvalidReason),
            ("reason", 5, SEFileChangeInvalidReason),
            ("reason", True, SEFileChangeInvalidReason),
            ("reason", ["a"], SEFileChangeInvalidReason),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"path": "a.md", "kind": "added"}
        data[field] = value

        with pytest.raises(exception):
            FileChange.model_validate(data)

    @pytest.mark.parametrize(
        "exception",
        [SEFileChangeInvalidKind, SEFileChangeInvalidPath, SEFileChangeInvalidReason],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFileChangeException)
        assert issubclass(SEInvalidFileChangeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FileChange.model_validate({"path": "a.md", "kind": "added", "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        change = FileChange(path="a.md", kind=ChangeKind.ADDED)

        with pytest.raises(ValidationError):
            change.path = "b.md"

    def test_round_trip(self) -> None:
        change = FileChange(path="a/b.md", kind=ChangeKind.ORPHAN, reason="no longer shipped")

        assert FileChange.model_validate(change.model_dump()) == change
        assert FileChange.model_validate_json(change.model_dump_json()) == change
