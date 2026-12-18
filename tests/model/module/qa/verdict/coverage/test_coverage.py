from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.verdict.coverage.coverage import VerdictCoverage
from hscaffold.model.module.qa.verdict.coverage.exception import (
    SEInvalidVerdictCoverageException,
    SEVerdictCoverageExceeded,
    SEVerdictCoverageInvalidCovered,
    SEVerdictCoverageInvalidDelivered,
)


def a_coverage(**changes: JsonValue) -> VerdictCoverage:
    data: Dict[str, JsonValue] = {"covered": 22, "delivered": 25}
    data.update(changes)
    return VerdictCoverage.model_validate(data)


class TestVerdictCoverage:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            VerdictCoverage.model_validate({})

    @pytest.mark.parametrize("field", ["covered", "delivered"])
    def test_a_missing_key_is_located_at_the_kebab_case_key(self, field: str) -> None:
        data: Dict[str, JsonValue] = {"covered": 22, "delivered": 25}
        del data[field]
        with pytest.raises(ValidationError) as caught:
            VerdictCoverage.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (field,)

    def test_full_valid_construction(self) -> None:
        coverage = VerdictCoverage(covered=22, delivered=25)
        assert (coverage.covered, coverage.delivered) == (22, 25)

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("covered", SEVerdictCoverageInvalidCovered),
            ("delivered", SEVerdictCoverageInvalidDelivered),
        ],
    )
    def test_none_becomes_the_default(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_coverage(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("covered", -1, SEVerdictCoverageInvalidCovered),
            ("covered", True, SEVerdictCoverageInvalidCovered),
            ("covered", "3", SEVerdictCoverageInvalidCovered),
            ("covered", 1.5, SEVerdictCoverageInvalidCovered),
            ("delivered", -1, SEVerdictCoverageInvalidDelivered),
            ("delivered", True, SEVerdictCoverageInvalidDelivered),
            ("delivered", "3", SEVerdictCoverageInvalidDelivered),
            ("delivered", 1.5, SEVerdictCoverageInvalidDelivered),
            ("covered", 26, SEVerdictCoverageExceeded),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_coverage(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_coverage(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_coverage().covered = 1

    def test_covered_may_equal_delivered(self) -> None:
        assert a_coverage(covered=25).ratio == 1.0

    def test_nothing_covered_of_nothing_delivered_is_valid(self) -> None:
        assert a_coverage(covered=0, delivered=0).ratio == 0.0

    def test_the_ratio_is_covered_over_delivered(self) -> None:
        assert a_coverage().ratio == 0.88

    def test_the_message_of_an_exception_names_the_kebab_case_key(self) -> None:
        with pytest.raises(SEVerdictCoverageInvalidCovered) as caught:
            a_coverage(covered=-1)
        assert "covered" in str(caught.value)

    @pytest.mark.parametrize(
        "exception",
        [SEVerdictCoverageExceeded, SEVerdictCoverageInvalidCovered, SEVerdictCoverageInvalidDelivered],
    )
    def test_each_coverage_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidVerdictCoverageException)
        assert issubclass(SEInvalidVerdictCoverageException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        coverage = a_coverage()
        assert VerdictCoverage.model_validate(coverage.model_dump(by_alias=True)) == coverage
        assert VerdictCoverage.model_validate_json(coverage.model_dump_json(by_alias=True)) == coverage
