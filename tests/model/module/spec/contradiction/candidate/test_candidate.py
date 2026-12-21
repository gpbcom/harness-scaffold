from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.contradiction.candidate.candidate import ContradictionCandidate
from hscaffold.model.module.spec.contradiction.candidate.exception import (
    SEContradictionCandidateInvalidFirst,
    SEContradictionCandidateInvalidSecond,
    SEContradictionCandidateInvalidSharedIds,
    SEContradictionCandidateInvalidStatus,
    SEContradictionCandidateSamePage,
    SEInvalidContradictionCandidateException,
)
from hscaffold.model.module.spec.contradiction.enums import ContradictionStatus
from hscaffold.model.module.spec.contradiction.statement.statement import ContradictionStatement

FIRST: Dict[str, JsonValue] = {"page": "a/one.md", "line": 3, "text": "It is 30 seconds.", "ids": ["A-1", "B-2"]}
SECOND: Dict[str, JsonValue] = {"page": "a/two.md", "line": 8, "text": "It is 60 seconds.", "ids": ["A-1", "B-2"]}
VALID: Dict[str, JsonValue] = {
    "first": FIRST,
    "second": SECOND,
    "shared_ids": ["A-1", "B-2"],
    "status": "possible",
}


def a_candidate(**changes: JsonValue) -> ContradictionCandidate:
    data: Dict[str, JsonValue] = dict(VALID)
    data.update(changes)
    return ContradictionCandidate.model_validate(data)


class TestContradictionCandidate:
    def test_defaults(self) -> None:
        values = {key: value for key, value in VALID.items() if key != "status"}
        assert ContradictionCandidate.model_validate(values).status is ContradictionStatus.POSSIBLE
        assert ContradictionCandidate.SHARED_IDS_MIN == 2

    @pytest.mark.parametrize("field", ["first", "second", "shared_ids"])
    def test_a_required_field_has_no_default(self, field: str) -> None:
        values = {key: value for key, value in VALID.items() if key != field}
        with pytest.raises(ValidationError):
            ContradictionCandidate.model_validate(values)

    def test_full_valid_construction(self) -> None:
        first = ContradictionStatement.model_validate(FIRST)
        second = ContradictionStatement.model_validate(SECOND)
        candidate = ContradictionCandidate(
            first=first,
            second=second,
            shared_ids=["A-1", "B-2"],
            status=ContradictionStatus.CONFIRMED,
        )
        assert candidate.first == first
        assert candidate.second == second
        assert candidate.shared_ids == ["A-1", "B-2"]
        assert candidate.status is ContradictionStatus.CONFIRMED

    def test_none_becomes_the_default(self) -> None:
        assert a_candidate(status=None).status is ContradictionStatus.POSSIBLE

    def test_a_status_is_accepted_as_its_value(self) -> None:
        assert a_candidate(status="cleared").status is ContradictionStatus.CLEARED

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("first", 3, SEContradictionCandidateInvalidFirst),
            ("first", "text", SEContradictionCandidateInvalidFirst),
            ("second", 3, SEContradictionCandidateInvalidSecond),
            ("second", "text", SEContradictionCandidateInvalidSecond),
            ("shared_ids", [], SEContradictionCandidateInvalidSharedIds),
            ("shared_ids", ["A-1"], SEContradictionCandidateInvalidSharedIds),
            ("shared_ids", ["A-1", ""], SEContradictionCandidateInvalidSharedIds),
            ("shared_ids", ["A-1", "B 2"], SEContradictionCandidateInvalidSharedIds),
            ("shared_ids", ["A-1", 3], SEContradictionCandidateInvalidSharedIds),
            ("shared_ids", "A-1", SEContradictionCandidateInvalidSharedIds),
            ("status", "unknown", SEContradictionCandidateInvalidStatus),
            ("status", 3, SEContradictionCandidateInvalidStatus),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_candidate(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_candidate(colour="red")

    def test_the_shared_ids_are_stored_sorted_and_unique(self) -> None:
        assert a_candidate(shared_ids=["C-3", "A-1", "C-3", "B-2"]).shared_ids == ["A-1", "B-2", "C-3"]

    def test_duplicated_shared_ids_count_once_towards_the_minimum(self) -> None:
        with pytest.raises(SEContradictionCandidateInvalidSharedIds):
            a_candidate(shared_ids=["A-1", "A-1"])

    def test_two_statements_of_one_page_are_refused(self) -> None:
        with pytest.raises(SEContradictionCandidateSamePage):
            a_candidate(second={**SECOND, "page": "a/one.md"})

    def test_with_status_returns_a_new_candidate_with_that_status(self) -> None:
        candidate = a_candidate()
        confirmed = candidate.with_status(ContradictionStatus.CONFIRMED)
        assert confirmed is not candidate
        assert confirmed.status is ContradictionStatus.CONFIRMED
        assert candidate.status is ContradictionStatus.POSSIBLE
        assert (confirmed.first, confirmed.second, confirmed.shared_ids) == (
            candidate.first,
            candidate.second,
            candidate.shared_ids,
        )

    def test_with_status_returns_a_validated_candidate(self) -> None:
        assert isinstance(a_candidate().with_status(ContradictionStatus.CLEARED), ContradictionCandidate)

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_candidate().status = ContradictionStatus.CLEARED

    def test_each_exception_derives_from_the_model_base(self) -> None:
        for exception in (
            SEContradictionCandidateInvalidFirst,
            SEContradictionCandidateInvalidSecond,
            SEContradictionCandidateInvalidSharedIds,
            SEContradictionCandidateInvalidStatus,
            SEContradictionCandidateSamePage,
        ):
            assert issubclass(exception, SEInvalidContradictionCandidateException)
        assert issubclass(SEInvalidContradictionCandidateException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        candidate = a_candidate()
        assert ContradictionCandidate.model_validate(candidate.model_dump(by_alias=True)) == candidate
        assert ContradictionCandidate.model_validate_json(candidate.model_dump_json(by_alias=True)) == candidate
