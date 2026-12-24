from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.board.branch.reference.exception import (
    SEBranchReferenceInvalidCommit,
    SEBranchReferenceInvalidName,
    SEInvalidBranchReferenceException,
)
from hscaffold.model.module.board.branch.reference.reference import BranchReference

SHA1 = "0123456789abcdef0123456789abcdef01234567"


def a_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {"name": "feature/billing", "commit": SHA1}
    data.update(changes)
    return data


class TestBranchReference:
    def test_defaults(self) -> None:
        assert all(field.is_required() for field in BranchReference.model_fields.values())

    def test_full_valid_construction(self) -> None:
        reference = BranchReference.model_validate(a_data())

        assert reference.name == "feature/billing"
        assert reference.commit == SHA1

    @pytest.mark.parametrize(
        ("field", "exception"),
        [("name", SEBranchReferenceInvalidName), ("commit", SEBranchReferenceInvalidCommit)],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            BranchReference.model_validate(a_data(**{field: None}))

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("name", None, SEBranchReferenceInvalidName),
            ("name", "", SEBranchReferenceInvalidName),
            ("name", 5, SEBranchReferenceInvalidName),
            ("name", True, SEBranchReferenceInvalidName),
            ("commit", None, SEBranchReferenceInvalidCommit),
            ("commit", "", SEBranchReferenceInvalidCommit),
            ("commit", 5, SEBranchReferenceInvalidCommit),
            ("commit", True, SEBranchReferenceInvalidCommit),
            ("commit", "0123456", SEBranchReferenceInvalidCommit),
            ("commit", "A" * 40, SEBranchReferenceInvalidCommit),
            ("commit", "g" * 40, SEBranchReferenceInvalidCommit),
            ("commit", "a" * 39, SEBranchReferenceInvalidCommit),
            ("commit", "a" * 41, SEBranchReferenceInvalidCommit),
            ("commit", "a" * 63, SEBranchReferenceInvalidCommit),
            ("commit", "a" * 65, SEBranchReferenceInvalidCommit),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            BranchReference.model_validate(a_data(**{field: value}))

    @pytest.mark.parametrize("commit", [SHA1, "f" * 64])
    def test_a_sha_1_or_sha_256_hash_is_accepted(self, commit: str) -> None:
        assert BranchReference.model_validate(a_data(commit=commit)).commit == commit

    @pytest.mark.parametrize("name", ["feature/a b", "feature/a..b", "feature/a.lock", "-feature", "feature/été"])
    def test_a_name_the_verdict_refuses_is_still_read(self, name: str) -> None:
        assert BranchReference.model_validate(a_data(name=name)).name == name

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BranchReference.model_validate(a_data(colour="red"))

    def test_the_model_is_frozen(self) -> None:
        reference = BranchReference.model_validate(a_data())

        with pytest.raises(ValidationError):
            reference.name = "main"

    @pytest.mark.parametrize("exception", [SEBranchReferenceInvalidCommit, SEBranchReferenceInvalidName])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidBranchReferenceException)
        assert issubclass(SEInvalidBranchReferenceException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        reference = BranchReference(name="feature/billing", commit=SHA1)

        assert BranchReference.model_validate(reference.model_dump()) == reference
        assert BranchReference.model_validate_json(reference.model_dump_json()) == reference
