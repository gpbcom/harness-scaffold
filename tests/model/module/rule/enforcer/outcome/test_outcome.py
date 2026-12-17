from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.outcome.exception import (
    SEEnforcerOutcomeInvalidFailed,
    SEEnforcerOutcomeInvalidFiles,
    SEInvalidEnforcerOutcomeException,
)
from hscaffold.model.module.rule.enforcer.outcome.outcome import EnforcerOutcome


class TestEnforcerOutcome:
    def test_defaults(self) -> None:
        outcome = EnforcerOutcome()

        assert outcome.failed is False
        assert outcome.files == []

    def test_full_valid_construction(self) -> None:
        outcome = EnforcerOutcome(failed=True, files=["  a/b.py ", "c.py"])

        assert outcome.failed is True
        assert outcome.files == ["a/b.py", "c.py"]

    def test_none_becomes_the_default(self) -> None:
        outcome = EnforcerOutcome.model_validate({"failed": None, "files": None})

        assert outcome.failed is False
        assert outcome.files == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("failed", "yes", SEEnforcerOutcomeInvalidFailed),
            ("failed", 1, SEEnforcerOutcomeInvalidFailed),
            ("failed", 0, SEEnforcerOutcomeInvalidFailed),
            ("failed", [], SEEnforcerOutcomeInvalidFailed),
            ("files", "a.py", SEEnforcerOutcomeInvalidFiles),
            ("files", 5, SEEnforcerOutcomeInvalidFiles),
            ("files", [5], SEEnforcerOutcomeInvalidFiles),
            ("files", [None], SEEnforcerOutcomeInvalidFiles),
            ("files", [""], SEEnforcerOutcomeInvalidFiles),
            ("files", ["   "], SEEnforcerOutcomeInvalidFiles),
            ("files", {"a": "b"}, SEEnforcerOutcomeInvalidFiles),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception):
            EnforcerOutcome.model_validate({field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            EnforcerOutcome.model_validate({"colour": "red"})

    def test_round_trip(self) -> None:
        outcome = EnforcerOutcome(failed=True, files=["a.py", "b/c.py"])

        assert EnforcerOutcome.model_validate(outcome.model_dump()) == outcome
        assert EnforcerOutcome.model_validate_json(outcome.model_dump_json()) == outcome

    def test_every_exception_is_an_invalid_model_exception(self) -> None:
        assert issubclass(SEEnforcerOutcomeInvalidFailed, SEInvalidEnforcerOutcomeException)
        assert issubclass(SEEnforcerOutcomeInvalidFiles, SEInvalidEnforcerOutcomeException)
        assert issubclass(SEInvalidEnforcerOutcomeException, SEInvalidModelException)

    def test_an_outcome_cannot_be_assigned_after_construction(self) -> None:
        outcome = EnforcerOutcome()

        with pytest.raises(ValidationError):
            outcome.failed = True

    def test_backslashes_in_files_become_forward_slashes(self) -> None:
        assert EnforcerOutcome(files=["a\\b\\c.py"]).files == ["a/b/c.py"]

    @pytest.mark.parametrize(
        ("files", "expected"),
        [
            (["a.py", "a.py", "b.py"], ["a.py", "b.py"]),
            (["a\\b.py", "a/b.py"], ["a/b.py"]),
            ([" a.py", "a.py "], ["a.py"]),
            (["b.py", "a.py", "b.py"], ["b.py", "a.py"]),
        ],
    )
    def test_duplicates_are_dropped_keeping_the_first(self, files: List[str], expected: List[str]) -> None:
        assert EnforcerOutcome(files=files).files == expected

    @pytest.mark.parametrize(
        ("relative", "expected"),
        [
            ("a/b.py", True),
            ("  a/b.py ", True),
            ("a\\b.py", True),
            ("c.py", False),
            ("a/b", False),
            ("", False),
        ],
    )
    def test_names_tells_whether_a_file_is_listed(self, relative: str, expected: bool) -> None:
        outcome = EnforcerOutcome(files=["a/b.py"])

        assert outcome.names(relative) is expected

    def test_a_json_object_with_files_is_accepted(self) -> None:
        data: Dict[str, JsonValue] = {"failed": True, "files": ["x.py"]}

        assert EnforcerOutcome.model_validate(data).files == ["x.py"]
