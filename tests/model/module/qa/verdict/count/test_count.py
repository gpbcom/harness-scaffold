from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import FindingKind
from hscaffold.model.module.qa.verdict.count.count import FindingCount
from hscaffold.model.module.qa.verdict.count.exception import (
    SEFindingCountInvalidCount,
    SEFindingCountInvalidKind,
    SEFindingCountInvalidRating,
    SEInvalidFindingCountException,
)


def valid_data() -> Dict[str, JsonValue]:
    return {"kind": "bug", "rating": "S1", "count": 2}


class TestFindingCount:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            FindingCount.model_validate({})
        for name in ("kind", "rating", "count"):
            assert FindingCount.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        item = FindingCount(kind=FindingKind.BUG, rating=" S1 ", count=1)

        assert item.kind is FindingKind.BUG
        assert (item.rating, item.count) == ("S1", 1)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("kind", SEFindingCountInvalidKind),
            ("rating", SEFindingCountInvalidRating),
            ("count", SEFindingCountInvalidCount),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            FindingCount.model_validate({**valid_data(), field: None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "unknown", SEFindingCountInvalidKind),
            ("kind", "", SEFindingCountInvalidKind),
            ("kind", 5, SEFindingCountInvalidKind),
            ("rating", "", SEFindingCountInvalidRating),
            ("rating", "  ", SEFindingCountInvalidRating),
            ("rating", 5, SEFindingCountInvalidRating),
            ("count", 0, SEFindingCountInvalidCount),
            ("count", -1, SEFindingCountInvalidCount),
            ("count", True, SEFindingCountInvalidCount),
            ("count", "2", SEFindingCountInvalidCount),
            ("count", 1.5, SEFindingCountInvalidCount),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            FindingCount.model_validate({**valid_data(), field: value})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            FindingCount.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        item = FindingCount.model_validate(valid_data())

        assert FindingCount.model_validate(item.model_dump()) == item
        assert FindingCount.model_validate_json(item.model_dump_json()) == item

    def test_the_model_is_frozen(self) -> None:
        item = FindingCount.model_validate(valid_data())

        with pytest.raises(ValidationError):
            item.count = 3

    @pytest.mark.parametrize(
        "exception", [SEFindingCountInvalidCount, SEFindingCountInvalidKind, SEFindingCountInvalidRating]
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidFindingCountException)
        assert issubclass(SEInvalidFindingCountException, SEInvalidModelException)
