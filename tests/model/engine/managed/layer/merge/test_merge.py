from __future__ import annotations

# Standard library imports
from typing import Dict, List, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.core.entry.value.value import JsonEntry
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.merge.exception import (
    SEInvalidPackMergeException,
    SEPackMergeDuplicateItem,
    SEPackMergeInvalidItems,
    SEPackMergeInvalidOverlaps,
)
from hscaffold.model.engine.managed.layer.merge.merge import PackMerge
from hscaffold.model.engine.managed.layer.overlap.overlap import PackOverlap


class TestPackMerge:
    @staticmethod
    def _item(key: str) -> PackItem:
        return PackItem(key=key, fields=[JsonEntry(key="tier", value="standard")], origin="default")

    def test_defaults(self) -> None:
        merge = PackMerge(items=[])

        assert merge.overlaps == []
        assert PackMerge.model_fields["items"].is_required()

    def test_full_valid_construction(self) -> None:
        items = [self._item("plan"), self._item("build")]
        overlap = PackOverlap(key="build", setting="tier", extension="deep", offered="light")

        merge = PackMerge(items=items, overlaps=[overlap])

        assert merge.items == items
        assert merge.overlaps == [overlap]

    def test_none_becomes_the_default(self) -> None:
        merge = PackMerge.model_validate({"items": [], "overlaps": None})

        assert merge.overlaps == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("items", None, SEPackMergeInvalidItems),
            ("items", "x", SEPackMergeInvalidItems),
            ("items", 5, SEPackMergeInvalidItems),
            ("overlaps", "x", SEPackMergeInvalidOverlaps),
            ("overlaps", 5, SEPackMergeInvalidOverlaps),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data: Dict[str, JsonValue] = {"items": []}
        data[field] = value

        with pytest.raises(exception):
            PackMerge.model_validate(data)

    @pytest.mark.parametrize("second_key", ["build", "  build "])
    def test_two_items_with_one_key_are_refused(self, second_key: str) -> None:
        with pytest.raises(SEPackMergeDuplicateItem):
            PackMerge(items=[self._item("build"), self._item(second_key)])

    @pytest.mark.parametrize(
        ("settings", "expected"),
        [([], True), (["tier"], False), (["tier", "limits"], False)],
    )
    def test_a_merge_is_clean_only_without_an_overlap(self, settings: List[str], expected: bool) -> None:
        overlaps = [PackOverlap(key="build", setting=setting) for setting in settings]

        assert PackMerge(items=[self._item("build")], overlaps=overlaps).clean is expected

    @pytest.mark.parametrize(
        "exception", [SEPackMergeDuplicateItem, SEPackMergeInvalidItems, SEPackMergeInvalidOverlaps]
    )
    def test_every_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPackMergeException)
        assert issubclass(SEInvalidPackMergeException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            PackMerge.model_validate({"items": [], "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        merge = PackMerge(items=[])

        with pytest.raises(ValidationError):
            merge.items = [self._item("build")]

    def test_round_trip(self) -> None:
        merge = PackMerge(
            items=[self._item("plan"), self._item("build")],
            overlaps=[PackOverlap(key="build", setting="tier", base="a", extension="b", offered="c")],
        )

        assert PackMerge.model_validate(merge.model_dump()) == merge
        assert PackMerge.model_validate_json(merge.model_dump_json()) == merge
