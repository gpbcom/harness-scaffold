from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.release.change.change import ReleaseChange
from hscaffold.model.module.board.release.change.exception import (
    SEInvalidReleaseChangeException,
    SEReleaseChangeInvalidBranch,
    SEReleaseChangeInvalidKind,
    SEReleaseChangeInvalidNumber,
    SEReleaseChangeInvalidTitle,
)
from hscaffold.model.module.board.release.enums import ChangeKind


def a_data() -> Dict[str, JsonValue]:
    return {"title": "Add the release workflow"}


class TestReleaseChange:
    def test_defaults(self) -> None:
        change = ReleaseChange(title="Add the release workflow")

        assert change.title == "Add the release workflow"
        assert change.number is None
        assert change.branch is None
        assert change.kind == ChangeKind.OTHER

    def test_full_valid_construction(self) -> None:
        change = ReleaseChange(
            number=42,
            title="  Add the release workflow  ",
            branch="  feature/T6.06  ",
            kind=ChangeKind.FEATURE,
        )

        assert change.number == 42
        assert change.title == "Add the release workflow"
        assert change.branch == "feature/T6.06"
        assert change.kind == ChangeKind.FEATURE

    def test_none_becomes_the_default(self) -> None:
        change = ReleaseChange.model_validate({**a_data(), "number": None, "branch": None, "kind": None})

        assert change.number is None
        assert change.branch is None
        assert change.kind == ChangeKind.OTHER

    def test_an_empty_branch_becomes_none(self) -> None:
        change = ReleaseChange.model_validate({**a_data(), "branch": "   "})

        assert change.branch is None

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("number", True, SEReleaseChangeInvalidNumber),
            ("number", 0, SEReleaseChangeInvalidNumber),
            ("number", -1, SEReleaseChangeInvalidNumber),
            ("number", "x", SEReleaseChangeInvalidNumber),
            ("title", None, SEReleaseChangeInvalidTitle),
            ("title", "", SEReleaseChangeInvalidTitle),
            ("title", "   ", SEReleaseChangeInvalidTitle),
            ("title", 5, SEReleaseChangeInvalidTitle),
            ("title", True, SEReleaseChangeInvalidTitle),
            ("branch", 5, SEReleaseChangeInvalidBranch),
            ("branch", True, SEReleaseChangeInvalidBranch),
            ("kind", "no-such-kind", SEReleaseChangeInvalidKind),
            ("kind", 5, SEReleaseChangeInvalidKind),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = a_data()
        data[field] = value

        with pytest.raises(exception):
            ReleaseChange.model_validate(data)

    def test_a_missing_title_is_refused(self) -> None:
        with pytest.raises(SEReleaseChangeInvalidTitle):
            ReleaseChange.model_validate({})

    @pytest.mark.parametrize(
        "exception",
        [
            SEReleaseChangeInvalidBranch,
            SEReleaseChangeInvalidKind,
            SEReleaseChangeInvalidNumber,
            SEReleaseChangeInvalidTitle,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidReleaseChangeException)
        assert issubclass(SEInvalidReleaseChangeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            ReleaseChange.model_validate({**a_data(), "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        change = ReleaseChange.model_validate(a_data())

        with pytest.raises(ValidationError):
            change.title = "Other"

    def test_round_trip(self) -> None:
        change = ReleaseChange(number=7, title="Fix it", branch="bugfix/it", kind=ChangeKind.BUGFIX)

        assert ReleaseChange.model_validate(change.model_dump(by_alias=True)) == change
        assert ReleaseChange.model_validate_json(change.model_dump_json(by_alias=True)) == change
