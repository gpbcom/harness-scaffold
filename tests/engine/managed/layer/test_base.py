from __future__ import annotations

from inspect import isabstract
from typing import Dict, List, Tuple

import pytest

from hscaffold.engine.managed.layer.application.application import LayerApplication
from hscaffold.engine.managed.layer.base import PackLayering
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError, SEPackLayerControlError
from hscaffold.engine.managed.layer.merge.merge import ThreeWayPackMerge
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from tests.engine.managed.layer.stand_in_layering import StandInLayering


class TestPackLayering:
    def _extension(self, name: str, *changes: LayerChange) -> PackExtension:
        extends = PackBase.model_validate("base@>=1,<2")
        return PackExtension(name=name, version="1", engine=">=0.1", extends=extends, changes=list(changes))

    def _change(self, key: str, text: str) -> LayerChange:
        return LayerChange.model_validate({"operation": LayerOperation.CHANGE, "key": key, "fields": {"text": text}})

    def _texts(self) -> Tuple[str, Dict[str, str]]:
        return "base", {"first": "one", "second": "two"}

    def test_the_base_cannot_be_built_alone(self) -> None:
        assert isabstract(PackLayering)
        assert PackLayering.__abstractmethods__ == frozenset({"items", "policy", "pack"})

    def test_a_layering_holds_the_application_and_the_merge(self) -> None:
        layering = StandInLayering()

        assert isinstance(layering.application, LayerApplication)
        assert isinstance(layering.merger, ThreeWayPackMerge)
        assert layering.logger is not None

    def test_no_extension_leaves_the_base_items_as_they_are(self) -> None:
        layering = StandInLayering()
        items = layering.items(self._texts(), "base")

        assert layering.layered(items, []) == items

    def test_extensions_apply_in_order_from_the_deepest_up_and_name_who_set_each_item(self) -> None:
        layering = StandInLayering()
        added = LayerChange.model_validate(
            {"operation": LayerOperation.ADD, "key": "third", "fields": {"text": "three"}}
        )
        company = self._extension("company", self._change("first", "company one"), added)
        team = self._extension("team", self._change("first", "team one"))

        items = layering.layered(layering.items(self._texts(), "base"), [company, team])

        assert [(item.key, item.serialize_fields(item.fields)["text"], item.origin) for item in items] == [
            ("first", "team one", "team"),
            ("second", "two", "base"),
            ("third", "three", "company"),
        ]

    def test_each_extension_has_the_policy_of_the_items_it_applies_to(self) -> None:
        layering = StandInLayering()
        company = self._extension("company", self._change("first", "control of the company"))
        team = self._extension("team", LayerChange(operation=LayerOperation.REMOVE, key="first"))

        with pytest.raises(SEPackLayerControlError):
            layering.layered(layering.items(self._texts(), "base"), [company, team])

    def test_applying_gives_the_pack_of_the_last_extension(self) -> None:
        extensions: List[PackExtension] = [
            self._extension("company", self._change("first", "company one")),
            self._extension("team", self._change("second", "team two")),
        ]

        pack = StandInLayering().apply(self._texts(), "base", extensions)

        assert pack == ("team", {"first": "company one", "second": "team two"})

    def test_applying_no_extension_is_refused(self) -> None:
        with pytest.raises(SEPackLayerChangeError):
            StandInLayering().apply(self._texts(), "base", [])

    def test_a_merge_keeps_the_changes_of_the_base_and_of_the_extension_that_do_not_overlap(self) -> None:
        offered = ("base", {"first": "one", "second": "new two"})
        extension = self._extension("team", self._change("first", "team one"))

        merge = StandInLayering().merge(self._texts(), extension, offered, "base")

        assert merge.clean
        assert [(item.key, item.serialize_fields(item.fields)["text"], item.origin) for item in merge.items] == [
            ("first", "team one", "team"),
            ("second", "new two", "base"),
        ]

    def test_a_merge_reports_the_setting_both_changed_and_keeps_the_extensions(self) -> None:
        offered = ("base", {"first": "new one", "second": "two"})
        extension = self._extension("team", self._change("first", "team one"))

        merge = StandInLayering().merge(self._texts(), extension, offered, "base")

        assert [(overlap.key, overlap.setting) for overlap in merge.overlaps] == [("first", "text")]
        assert merge.items[0].serialize_fields(merge.items[0].fields)["text"] == "team one"

    def test_a_merge_applies_the_policy_of_the_offered_base(self) -> None:
        offered = ("base", {"first": "control of the new base", "second": "two"})
        extension = self._extension("team", LayerChange(operation=LayerOperation.REMOVE, key="first"))

        with pytest.raises(SEPackLayerControlError):
            StandInLayering().merge(self._texts(), extension, offered, "base")
