from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type, Union

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.count.count import CountEntry
from hscaffold.model.core.entry.group.exception import (
    SECountGroupInvalidCounts,
    SECountGroupInvalidKey,
    SEInvalidCountGroupException,
)
from hscaffold.model.core.entry.group.group import CountGroup

VALID: Dict[str, JsonValue] = {"key": "python", "counts": {"tests": 3, "files": 0}}


class TestCountGroup:
    def test_defaults(self) -> None:
        assert CountGroup(key="python").counts == []

    def test_full_valid_construction(self) -> None:
        counts = [CountEntry(key="tests", count=3), CountEntry(key="files", count=0)]
        group = CountGroup(key="python", counts=counts)
        assert (group.key, group.counts) == ("python", counts)

    def test_none_becomes_the_default(self) -> None:
        assert CountGroup.model_validate({"key": "python", "counts": None}) == CountGroup(key="python")
        with pytest.raises(SECountGroupInvalidKey):
            CountGroup.model_validate({**VALID, "key": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("key", "", SECountGroupInvalidKey),
            ("key", 1, SECountGroupInvalidKey),
            ("key", True, SECountGroupInvalidKey),
            ("counts", "tests", SECountGroupInvalidCounts),
            ("counts", 3, SECountGroupInvalidCounts),
            ("counts", [3], SECountGroupInvalidCounts),
            ("counts", {"": 1}, SECountGroupInvalidCounts),
            ("counts", {"tests": -1}, SECountGroupInvalidCounts),
            ("counts", {"tests": True}, SECountGroupInvalidCounts),
            ("counts", {"tests": None}, SECountGroupInvalidCounts),
            ("counts", [{"key": "tests"}], SECountGroupInvalidCounts),
            ("counts", [{"key": "tests", "count": -1}], SECountGroupInvalidCounts),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        with pytest.raises(exception) as raised:
            CountGroup.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidCountGroupException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            CountGroup.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        group = CountGroup.model_validate(VALID)
        assert CountGroup.model_validate(group.model_dump()) == group
        assert CountGroup.model_validate_json(group.model_dump_json()) == group

    def test_counts_are_read_from_a_mapping_in_its_order(self) -> None:
        group = CountGroup.model_validate({"key": "python", "counts": {"tests": 3, "files": 1, "lines": 2}})
        assert group.counts == [
            CountEntry(key="tests", count=3),
            CountEntry(key="files", count=1),
            CountEntry(key="lines", count=2),
        ]

    def test_counts_are_read_from_a_list_of_mappings(self) -> None:
        group = CountGroup.model_validate({"key": "python", "counts": [{"key": "tests", "count": 3}]})
        assert group.counts == [CountEntry(key="tests", count=3)]

    @pytest.mark.parametrize(
        "counts",
        [
            [CountEntry(key="tests", count=1), CountEntry(key="tests", count=2)],
            [{"key": "tests", "count": 1}, {"key": "tests", "count": 1}],
        ],
    )
    def test_a_name_given_twice_is_refused(self, counts: Union[List[CountEntry], List[Dict[str, JsonValue]]]) -> None:
        with pytest.raises(SECountGroupInvalidCounts):
            CountGroup.model_validate({"key": "python", "counts": counts})

    def test_the_dump_writes_the_counts_back_as_the_mapping(self) -> None:
        group = CountGroup.model_validate(VALID)
        dumped = group.model_dump()
        assert dumped == VALID
        assert list(dumped["counts"]) == ["tests", "files"]

    def test_the_model_is_frozen(self) -> None:
        group = CountGroup.model_validate(VALID)
        with pytest.raises(ValidationError):
            group.counts = []
