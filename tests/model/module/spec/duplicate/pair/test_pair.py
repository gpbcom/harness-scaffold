from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.spec.duplicate.enums import DuplicateKind, DuplicateReason, DuplicateStatus
from hscaffold.model.module.spec.duplicate.pair.exception import (
    SEDuplicatePairInvalidFirst,
    SEDuplicatePairInvalidFirstId,
    SEDuplicatePairInvalidKind,
    SEDuplicatePairInvalidReasons,
    SEDuplicatePairInvalidSecond,
    SEDuplicatePairInvalidSecondId,
    SEDuplicatePairInvalidShared,
    SEDuplicatePairInvalidStatus,
    SEDuplicatePairSamePage,
    SEInvalidDuplicatePairException,
)
from hscaffold.model.module.spec.duplicate.pair.pair import DuplicatePair


def the_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "kind": "entity",
        "first": "02-functional/data/e-f4-01-page.md",
        "second": "02-functional/data/e-f4-02-sheet.md",
        "first_id": "E-F4-01",
        "second_id": "E-F4-02",
        "reasons": ["name"],
    }
    data.update(changes)
    return data


def a_pair(**changes: JsonValue) -> DuplicatePair:
    return DuplicatePair.model_validate(the_data(**changes))


class TestDuplicatePair:
    def test_defaults(self) -> None:
        pair = a_pair()
        assert (pair.shared, pair.status) == ([], DuplicateStatus.POSSIBLE)

    def test_full_valid_construction(self) -> None:
        pair = DuplicatePair(
            kind=DuplicateKind.PERSONA,
            first="personas/p-01.md",
            second="personas/p-02.md",
            first_id="P01",
            second_id="P02",
            reasons=[DuplicateReason.ALIAS, DuplicateReason.USE_CASES],
            shared=["UC-F4-12"],
            status=DuplicateStatus.CONFIRMED,
        )
        assert (pair.kind, pair.first, pair.second) == (
            DuplicateKind.PERSONA,
            "personas/p-01.md",
            "personas/p-02.md",
        )
        assert (pair.first_id, pair.second_id) == ("P01", "P02")
        assert pair.reasons == [DuplicateReason.ALIAS, DuplicateReason.USE_CASES]
        assert (pair.shared, pair.status) == (["UC-F4-12"], DuplicateStatus.CONFIRMED)

    def test_none_becomes_the_default(self) -> None:
        pair = a_pair(shared=None, status=None)
        assert (pair.shared, pair.status) == ([], DuplicateStatus.POSSIBLE)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("kind", None, SEDuplicatePairInvalidKind),
            ("kind", "page", SEDuplicatePairInvalidKind),
            ("kind", 7, SEDuplicatePairInvalidKind),
            ("first", None, SEDuplicatePairInvalidFirst),
            ("first", "", SEDuplicatePairInvalidFirst),
            ("first", "   ", SEDuplicatePairInvalidFirst),
            ("first", 7, SEDuplicatePairInvalidFirst),
            ("first", "a\\b.md", SEDuplicatePairInvalidFirst),
            ("first", "/a/b.md", SEDuplicatePairInvalidFirst),
            ("first", "a/../b.md", SEDuplicatePairInvalidFirst),
            ("second", None, SEDuplicatePairInvalidSecond),
            ("second", "", SEDuplicatePairInvalidSecond),
            ("second", "   ", SEDuplicatePairInvalidSecond),
            ("second", 7, SEDuplicatePairInvalidSecond),
            ("second", "a\\b.md", SEDuplicatePairInvalidSecond),
            ("second", "/a/b.md", SEDuplicatePairInvalidSecond),
            ("second", "../b.md", SEDuplicatePairInvalidSecond),
            ("first_id", None, SEDuplicatePairInvalidFirstId),
            ("first_id", "", SEDuplicatePairInvalidFirstId),
            ("first_id", "e-f4-06", SEDuplicatePairInvalidFirstId),
            ("first_id", 7, SEDuplicatePairInvalidFirstId),
            ("second_id", None, SEDuplicatePairInvalidSecondId),
            ("second_id", "", SEDuplicatePairInvalidSecondId),
            ("second_id", "e-f4-06", SEDuplicatePairInvalidSecondId),
            ("second_id", 7, SEDuplicatePairInvalidSecondId),
            ("reasons", None, SEDuplicatePairInvalidReasons),
            ("reasons", [], SEDuplicatePairInvalidReasons),
            ("reasons", ["name", "name"], SEDuplicatePairInvalidReasons),
            ("reasons", ["colour"], SEDuplicatePairInvalidReasons),
            ("reasons", [7], SEDuplicatePairInvalidReasons),
            ("reasons", "name", SEDuplicatePairInvalidReasons),
            ("reasons", True, SEDuplicatePairInvalidReasons),
            ("shared", "title", SEDuplicatePairInvalidShared),
            ("shared", True, SEDuplicatePairInvalidShared),
            ("shared", [7], SEDuplicatePairInvalidShared),
            ("shared", [""], SEDuplicatePairInvalidShared),
            ("shared", ["   "], SEDuplicatePairInvalidShared),
            ("shared", ["one\ntwo"], SEDuplicatePairInvalidShared),
            ("status", "done", SEDuplicatePairInvalidStatus),
            ("status", 7, SEDuplicatePairInvalidStatus),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_pair(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_pair(colour="red")

    def test_round_trip(self) -> None:
        pair = a_pair(shared=["title"], status="cleared")
        dumped = pair.model_dump(mode="json", by_alias=True)
        assert (dumped["first-id"], dumped["second-id"]) == ("E-F4-01", "E-F4-02")
        assert DuplicatePair.model_validate(dumped) == pair
        assert DuplicatePair.model_validate_json(pair.model_dump_json(by_alias=True)) == pair

    @pytest.mark.parametrize(
        "changes",
        [{"second": "02-functional/data/e-f4-01-page.md"}, {"second_id": "E-F4-01"}],
    )
    def test_the_same_page_or_the_same_id_twice_is_refused(self, changes: Dict[str, JsonValue]) -> None:
        with pytest.raises(SEDuplicatePairSamePage):
            a_pair(**changes)

    @pytest.mark.parametrize("identifier", ["E-F4-06", "U05"])
    def test_an_id_of_the_specifications_is_accepted(self, identifier: str) -> None:
        assert a_pair(first_id=identifier).first_id == identifier

    def test_the_pages_the_ids_and_the_shared_names_are_stripped(self) -> None:
        pair = a_pair(first=" a.md ", second=" b.md ", first_id=" U01 ", second_id=" U02 ", shared=[" title "])
        assert (pair.first, pair.second, pair.first_id, pair.second_id, pair.shared) == (
            "a.md",
            "b.md",
            "U01",
            "U02",
            ["title"],
        )

    def test_with_status_gives_a_new_pair(self) -> None:
        pair = a_pair()
        confirmed = pair.with_status(DuplicateStatus.CONFIRMED)
        assert confirmed is not pair
        assert (pair.status, confirmed.status) == (DuplicateStatus.POSSIBLE, DuplicateStatus.CONFIRMED)
        assert confirmed == a_pair(status="confirmed")

    def test_with_status_validates_the_status(self) -> None:
        with pytest.raises(SEDuplicatePairInvalidStatus):
            a_pair().with_status("nothing")  # type: ignore[arg-type]

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_pair().first = "c.md"

    @pytest.mark.parametrize(
        "exception",
        [
            SEDuplicatePairInvalidFirst,
            SEDuplicatePairInvalidFirstId,
            SEDuplicatePairInvalidKind,
            SEDuplicatePairInvalidReasons,
            SEDuplicatePairInvalidSecond,
            SEDuplicatePairInvalidSecondId,
            SEDuplicatePairInvalidShared,
            SEDuplicatePairInvalidStatus,
            SEDuplicatePairSamePage,
        ],
    )
    def test_each_pair_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidDuplicatePairException)
        assert issubclass(SEInvalidDuplicatePairException, SEInvalidModelException)
