from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.release.delta.delta import ReleaseDelta
from hscaffold.model.module.qa.release.delta.exception import (
    SEInvalidReleaseDeltaException,
    SEReleaseDeltaInvalidAdded,
    SEReleaseDeltaInvalidChanged,
    SEReleaseDeltaInvalidNotYetDelivered,
    SEReleaseDeltaInvalidPrevious,
    SEReleaseDeltaInvalidRelease,
    SEReleaseDeltaInvalidUnchanged,
    SEReleaseDeltaOverlap,
)


def a_delta_data(**changes: JsonValue) -> Dict[str, JsonValue]:
    data: Dict[str, JsonValue] = {
        "release": "2026.2",
        "previous": "2026.1",
        "added": ["UC-A1-04"],
        "changed": ["UC-A1-02"],
        "unchanged": ["UC-A1-01"],
        "not-yet-delivered": ["UC-A1-09"],
    }
    data.update(changes)
    return data


def a_delta(**changes: JsonValue) -> ReleaseDelta:
    return ReleaseDelta.model_validate(a_delta_data(**changes))


class TestReleaseDelta:
    def test_defaults(self) -> None:
        delta = ReleaseDelta.model_validate({"release": "2026.1"})
        assert delta.previous is None
        assert delta.added == []
        assert delta.changed == []
        assert delta.unchanged == []
        assert delta.not_yet_delivered == []

    def test_full_valid_construction(self) -> None:
        delta = ReleaseDelta(
            release="2026.2",
            previous="2026.1",
            added=["UC-A1-04"],
            changed=["UC-A1-02"],
            unchanged=["UC-A1-01"],
            not_yet_delivered=["UC-A1-09"],
        )
        assert delta.release == "2026.2"
        assert delta.previous == "2026.1"
        assert delta.added == ["UC-A1-04"]
        assert delta.changed == ["UC-A1-02"]
        assert delta.unchanged == ["UC-A1-01"]
        assert delta.not_yet_delivered == ["UC-A1-09"]

    @pytest.mark.parametrize("field", ["previous", "added", "changed", "unchanged", "not-yet-delivered"])
    def test_none_becomes_the_default(self, field: str) -> None:
        delta = a_delta(**{field: None})
        assert getattr(delta, field.replace("-", "_")) == ([] if field != "previous" else None)

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("release", "", SEReleaseDeltaInvalidRelease),
            ("release", "   ", SEReleaseDeltaInvalidRelease),
            ("release", "two words", SEReleaseDeltaInvalidRelease),
            ("release", 3, SEReleaseDeltaInvalidRelease),
            ("release", True, SEReleaseDeltaInvalidRelease),
            ("release", None, SEReleaseDeltaInvalidRelease),
            ("previous", "", SEReleaseDeltaInvalidPrevious),
            ("previous", "two words", SEReleaseDeltaInvalidPrevious),
            ("previous", 3, SEReleaseDeltaInvalidPrevious),
            ("added", "UC-A1-04", SEReleaseDeltaInvalidAdded),
            ("added", ["not an id"], SEReleaseDeltaInvalidAdded),
            ("added", ["UC-A1-04", "UC-A1-04"], SEReleaseDeltaInvalidAdded),
            ("added", [3], SEReleaseDeltaInvalidAdded),
            ("added", [""], SEReleaseDeltaInvalidAdded),
            ("changed", "UC-A1-02", SEReleaseDeltaInvalidChanged),
            ("changed", ["not an id"], SEReleaseDeltaInvalidChanged),
            ("changed", ["UC-A1-02", "UC-A1-02"], SEReleaseDeltaInvalidChanged),
            ("changed", [3], SEReleaseDeltaInvalidChanged),
            ("unchanged", "UC-A1-01", SEReleaseDeltaInvalidUnchanged),
            ("unchanged", ["not an id"], SEReleaseDeltaInvalidUnchanged),
            ("unchanged", ["UC-A1-01", "UC-A1-01"], SEReleaseDeltaInvalidUnchanged),
            ("unchanged", [3], SEReleaseDeltaInvalidUnchanged),
            ("not-yet-delivered", "UC-A1-09", SEReleaseDeltaInvalidNotYetDelivered),
            ("not-yet-delivered", ["not an id"], SEReleaseDeltaInvalidNotYetDelivered),
            ("not-yet-delivered", ["UC-A1-09", "UC-A1-09"], SEReleaseDeltaInvalidNotYetDelivered),
            ("not-yet-delivered", [3], SEReleaseDeltaInvalidNotYetDelivered),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_delta(**{field: bad})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_delta(colour="red")

    def test_round_trip(self) -> None:
        delta = a_delta()
        dumped = delta.model_dump(by_alias=True)
        assert "not-yet-delivered" in dumped
        assert dumped["not-yet-delivered"] == ["UC-A1-09"]
        assert ReleaseDelta.model_validate(dumped) == delta
        assert ReleaseDelta.model_validate_json(delta.model_dump_json(by_alias=True)) == delta

    @pytest.mark.parametrize("field", ["added", "changed", "unchanged", "not-yet-delivered"])
    def test_a_list_comes_back_sorted(self, field: str) -> None:
        unsorted: List[JsonValue] = ["UC-A1-07", "BR-A1-02", "D21", "UC-A1-03"]
        delta = a_delta(**{"added": [], "changed": [], "unchanged": [], "not-yet-delivered": [], field: unsorted})
        assert getattr(delta, field.replace("-", "_")) == ["BR-A1-02", "D21", "UC-A1-03", "UC-A1-07"]

    @pytest.mark.parametrize(
        ("first", "second"),
        [
            ("added", "changed"),
            ("added", "unchanged"),
            ("added", "not-yet-delivered"),
            ("changed", "unchanged"),
            ("changed", "not-yet-delivered"),
            ("unchanged", "not-yet-delivered"),
        ],
    )
    def test_an_id_in_two_lists_is_refused_and_named(self, first: str, second: str) -> None:
        data = a_delta_data(added=[], changed=[], unchanged=[])
        data["not-yet-delivered"] = []
        data[first] = ["UC-A1-05"]
        data[second] = ["UC-A1-05"]
        with pytest.raises(SEReleaseDeltaOverlap) as caught:
            ReleaseDelta.model_validate(data)
        assert "UC-A1-05" in str(caught.value)

    def test_to_compile_is_the_added_and_the_changed_ids_sorted(self) -> None:
        delta = a_delta(
            added=["UC-A1-09", "UC-A1-01"], changed=["UC-A1-05", "BR-A1-01"], unchanged=[], **{"not-yet-delivered": []}
        )
        assert delta.to_compile == ["BR-A1-01", "UC-A1-01", "UC-A1-05", "UC-A1-09"]

    def test_to_compile_is_empty_when_nothing_is_added_or_changed(self) -> None:
        assert a_delta(added=[], changed=[]).to_compile == []

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_delta().release = "2026.3"

    def test_each_delta_exception_derives_from_the_model_base(self) -> None:
        assert issubclass(SEInvalidReleaseDeltaException, SEInvalidModelException)
        for exception in (
            SEReleaseDeltaInvalidAdded,
            SEReleaseDeltaInvalidChanged,
            SEReleaseDeltaInvalidNotYetDelivered,
            SEReleaseDeltaInvalidPrevious,
            SEReleaseDeltaInvalidRelease,
            SEReleaseDeltaInvalidUnchanged,
            SEReleaseDeltaOverlap,
        ):
            assert issubclass(exception, SEInvalidReleaseDeltaException)
