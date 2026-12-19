from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.approval.change.change import RequiredChange
from hscaffold.model.module.lifecycle.approval.change.enums import ChangeCaller
from hscaffold.model.module.lifecycle.approval.change.set.exception import (
    SEInvalidRequiredChangeSetException,
    SERequiredChangeSetDuplicatePath,
    SERequiredChangeSetInvalidChanges,
)
from hscaffold.model.module.lifecycle.approval.change.set.set import RequiredChangeSet


def a_change(path: str = ".claude/settings.json") -> RequiredChange:
    return RequiredChange(
        file=ManagedFile(
            path=path, tool="claude-code", kind=ManagedFileKind.PERMISSIONS, template="claude/settings.json"
        ),
        content="{}\n",
        summary="Adds the permissions.",
        caller="no-force-push",
        caller_kind=ChangeCaller.RULE,
    )


class TestRequiredChangeSet:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            RequiredChangeSet.model_validate({})

    def test_full_valid_construction(self) -> None:
        first, second = a_change(".github/ci.yml"), a_change(".claude/settings.json")

        change_set = RequiredChangeSet(changes=[first, second])

        assert change_set.changes == [first, second]

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SERequiredChangeSetInvalidChanges):
            RequiredChangeSet.model_validate({"changes": None})

    @pytest.mark.parametrize("value", [[], (), "a", 5, {"a": 1}, True])
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        with pytest.raises(SERequiredChangeSetInvalidChanges):
            RequiredChangeSet.model_validate({"changes": value})

    def test_an_empty_list_is_refused(self) -> None:
        with pytest.raises(SERequiredChangeSetInvalidChanges):
            RequiredChangeSet(changes=[])

    def test_two_changes_with_the_same_path_are_refused(self) -> None:
        with pytest.raises(SERequiredChangeSetDuplicatePath):
            RequiredChangeSet(changes=[a_change(".claude/a.json"), a_change(".claude/a.json")])

    def test_paths_gives_the_sorted_paths(self) -> None:
        change_set = RequiredChangeSet(changes=[a_change(".github/b.yml"), a_change(".claude/a.json")])

        assert change_set.paths == [".claude/a.json", ".github/b.yml"]
        assert [change.file.path for change in change_set.changes] == [".github/b.yml", ".claude/a.json"]

    @pytest.mark.parametrize("exception", [SERequiredChangeSetDuplicatePath, SERequiredChangeSetInvalidChanges])
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidRequiredChangeSetException)
        assert issubclass(SEInvalidRequiredChangeSetException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        data: Dict[str, JsonValue] = {"changes": [a_change().model_dump()], "colour": "red"}

        with pytest.raises(ValidationError):
            RequiredChangeSet.model_validate(data)

    def test_the_model_is_frozen(self) -> None:
        change_set = RequiredChangeSet(changes=[a_change()])
        other: List[RequiredChange] = []

        with pytest.raises(ValidationError):
            change_set.changes = other

    def test_round_trip(self) -> None:
        change_set = RequiredChangeSet(changes=[a_change(".github/b.yml"), a_change()])

        assert RequiredChangeSet.model_validate(change_set.model_dump()) == change_set
        assert RequiredChangeSet.model_validate_json(change_set.model_dump_json()) == change_set
