from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.budget.file.exception import (
    SEBudgetFileInvalidPath,
    SEBudgetFileInvalidSizeBytes,
    SEInvalidBudgetFileException,
)
from hscaffold.model.module.rule.budget.file.file import BudgetFile


class TestBudgetFile:
    def test_defaults(self) -> None:
        assert BudgetFile.SIZE_BYTES_MIN == 0
        with pytest.raises(ValidationError):
            BudgetFile.model_validate({})

    def test_full_valid_construction(self) -> None:
        file = BudgetFile.model_validate({"path": " docs\\rules\\index.md ", "size_bytes": 1200})

        assert file.path == "docs/rules/index.md"
        assert file.size_bytes == 1200

    def test_zero_bytes_is_accepted(self) -> None:
        assert BudgetFile(path="a.md", size_bytes=0).size_bytes == 0

    def test_none_is_refused_as_both_fields_are_required(self) -> None:
        with pytest.raises(SEBudgetFileInvalidPath):
            BudgetFile.model_validate({"path": None, "size_bytes": 1})
        with pytest.raises(SEBudgetFileInvalidSizeBytes):
            BudgetFile.model_validate({"path": "a.md", "size_bytes": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("path", 5, SEBudgetFileInvalidPath),
            ("path", True, SEBudgetFileInvalidPath),
            ("path", "", SEBudgetFileInvalidPath),
            ("path", "   ", SEBudgetFileInvalidPath),
            ("size_bytes", True, SEBudgetFileInvalidSizeBytes),
            ("size_bytes", -1, SEBudgetFileInvalidSizeBytes),
            ("size_bytes", "3", SEBudgetFileInvalidSizeBytes),
            ("size_bytes", 1.5, SEBudgetFileInvalidSizeBytes),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"path": "a.md", "size_bytes": 1}
        data[field] = value

        with pytest.raises(exception):
            BudgetFile.model_validate(data)

    @pytest.mark.parametrize("exception", [SEBudgetFileInvalidPath, SEBudgetFileInvalidSizeBytes])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidBudgetFileException)
        assert issubclass(SEInvalidBudgetFileException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            BudgetFile.model_validate({"path": "a.md", "size_bytes": 1, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            BudgetFile(path="a.md", size_bytes=1).size_bytes = 2

    def test_round_trip(self) -> None:
        file = BudgetFile(path="docs/a.md", size_bytes=77)

        assert BudgetFile.model_validate(file.model_dump()) == file
        assert BudgetFile.model_validate_json(file.model_dump_json()) == file
