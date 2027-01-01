from __future__ import annotations

from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.engine.managed.layer.application.application import LayerApplication
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError
from hscaffold.engine.managed.layer.merge.merge import ThreeWayPackMerge
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation, OverlapChoice
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.merge.merge import PackMerge
from hscaffold.model.engine.managed.layer.overlap.overlap import PackOverlap
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy


class TestThreeWayPackMerge:
    @staticmethod
    def an_item(key: str, fields: Dict[str, JsonValue]) -> PackItem:
        return PackItem.model_validate({"key": key, "fields": fields, "origin": "default"})

    def a_base(self, **changed: Optional[Dict[str, JsonValue]]) -> List[PackItem]:
        """Build the base the extension was made against, or a newer one: ``None`` drops an item."""
        items: Dict[str, Optional[Dict[str, JsonValue]]] = {
            "plan": {"tier": "large", "instructions": "Plan the work."},
            "build": {"tier": "medium", "rounds": 2},
            "lint": {"tier": "small"},
        }
        items.update(changed)
        return [self.an_item(key, fields) for key, fields in items.items() if fields is not None]

    @staticmethod
    def an_extension(*changes: LayerChange) -> PackExtension:
        return PackExtension(
            name="team",
            version="1.0.0",
            engine=">=1",
            extends=PackBase.model_validate("default@>=1,<2"),
            base="1.0.0",
            changes=list(changes),
        )

    @staticmethod
    def a_change(
        operation: LayerOperation,
        key: str,
        fields: Optional[Dict[str, JsonValue]] = None,
        after: Optional[str] = None,
    ) -> LayerChange:
        reason = "not needed here" if operation == LayerOperation.OFF else None
        return LayerChange.model_validate(
            {"operation": operation, "key": key, "after": after, "fields": fields or {}, "reason": reason}
        )

    def merge(self, offered: List[PackItem], *changes: LayerChange) -> PackMerge:
        policy = LayerPolicy(operations=list(LayerOperation), appendable=["instructions"])
        return ThreeWayPackMerge().merge(self.a_base(), self.an_extension(*changes), offered, policy)

    @staticmethod
    def fields_by_key(merge: PackMerge) -> Dict[str, Dict[str, JsonValue]]:
        return {item.key: item.serialize_fields(item.fields) for item in merge.items}

    def test_changes_of_different_items_both_survive(self) -> None:
        merge = self.merge(
            self.a_base(lint={"tier": "medium"}),
            self.a_change(LayerOperation.CHANGE, "build", {"tier": "large"}),
        )
        assert merge.clean is True
        assert merge.overlaps == []
        assert self.fields_by_key(merge)["build"] == {"tier": "large", "rounds": 2}
        assert self.fields_by_key(merge)["lint"] == {"tier": "medium"}

    def test_changes_of_different_fields_of_one_item_both_survive(self) -> None:
        merge = self.merge(
            self.a_base(build={"tier": "medium", "rounds": 4}),
            self.a_change(LayerOperation.CHANGE, "build", {"tier": "large"}),
        )
        assert merge.clean is True
        assert self.fields_by_key(merge)["build"] == {"tier": "large", "rounds": 4}

    def test_a_new_item_of_the_base_and_one_of_the_extension_both_survive(self) -> None:
        merge = self.merge(
            self.a_base(document={"tier": "small"}),
            self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}, after="plan"),
        )
        assert merge.clean is True
        assert [item.key for item in merge.items] == ["plan", "audit", "build", "lint", "document"]
        assert [item.origin for item in merge.items] == ["default", "team", "default", "default", "default"]

    @pytest.mark.parametrize("operation", [LayerOperation.REMOVE, LayerOperation.OFF, LayerOperation.REPLACE])
    def test_a_change_of_a_whole_item_the_base_left_alone_is_clean(self, operation: LayerOperation) -> None:
        fields: Dict[str, JsonValue] = {"tier": "large"} if operation == LayerOperation.REPLACE else {}
        merge = self.merge(self.a_base(plan={"tier": "small"}), self.a_change(operation, "lint", fields))
        assert merge.clean is True
        assert self.fields_by_key(merge)["plan"] == {"tier": "small"}
        assert self.fields_by_key(merge).get("lint") == (fields or None)

    def test_a_field_both_changed_is_reported_and_keeps_the_value_of_the_extension(self) -> None:
        merge = self.merge(
            self.a_base(build={"tier": "small", "rounds": 2}),
            self.a_change(LayerOperation.CHANGE, "build", {"tier": "large"}),
        )
        assert merge.clean is False
        assert merge.overlaps == [
            PackOverlap(key="build", setting="tier", base="medium", extension="large", offered="small")
        ]
        assert self.fields_by_key(merge)["build"] == {"tier": "large", "rounds": 2}

    def test_appended_text_on_a_text_the_base_changed_is_reported(self) -> None:
        merge = self.merge(
            self.a_base(plan={"tier": "large", "instructions": "Plan well."}),
            self.a_change(LayerOperation.APPEND, "plan", {"instructions": "Name the risks."}),
        )
        assert merge.overlaps == [
            PackOverlap(
                key="plan",
                setting="instructions",
                base="Plan the work.",
                extension="Name the risks.",
                offered="Plan well.",
            )
        ]
        assert self.fields_by_key(merge)["plan"]["instructions"] == "Plan well.\n\nName the risks."

    def test_a_setting_of_an_item_the_base_removed_is_reported_and_left_out(self) -> None:
        merge = self.merge(self.a_base(build=None), self.a_change(LayerOperation.CHANGE, "build", {"tier": "large"}))
        assert merge.overlaps == [
            PackOverlap(key="build", setting="tier", base="medium", extension="large", offered=None)
        ]
        assert [item.key for item in merge.items] == ["plan", "lint"]

    @pytest.mark.parametrize("operation", [LayerOperation.REMOVE, LayerOperation.OFF, LayerOperation.REPLACE])
    def test_a_whole_item_the_base_changed_is_reported_and_keeps_the_extension(self, operation: LayerOperation) -> None:
        fields: Dict[str, JsonValue] = {"tier": "large"} if operation == LayerOperation.REPLACE else {}
        merge = self.merge(self.a_base(lint={"tier": "medium"}), self.a_change(operation, "lint", fields))
        assert [(overlap.key, overlap.setting) for overlap in merge.overlaps] == [("lint", PackOverlap.WHOLE)]
        assert self.fields_by_key(merge).get("lint") == (fields or None)

    @pytest.mark.parametrize("operation", [LayerOperation.REMOVE, LayerOperation.OFF, LayerOperation.REPLACE])
    def test_a_whole_item_the_base_removed_is_reported_and_left_out(self, operation: LayerOperation) -> None:
        fields: Dict[str, JsonValue] = {"tier": "large"} if operation == LayerOperation.REPLACE else {}
        merge = self.merge(self.a_base(lint=None), self.a_change(operation, "lint", fields))
        assert [(overlap.key, overlap.setting) for overlap in merge.overlaps] == [("lint", PackOverlap.WHOLE)]
        assert [item.key for item in merge.items] == ["plan", "build"]

    def test_an_item_both_added_is_reported_and_keeps_the_extension(self) -> None:
        merge = self.merge(
            self.a_base(audit={"tier": "medium"}),
            self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}),
        )
        assert [(overlap.key, overlap.setting) for overlap in merge.overlaps] == [("audit", PackOverlap.WHOLE)]
        assert [item.key for item in merge.items].count("audit") == 1
        assert self.fields_by_key(merge)["audit"] == {"tier": "small"}

    def test_an_item_added_after_one_the_base_removed_is_reported_and_left_out(self) -> None:
        merge = self.merge(
            self.a_base(lint=None),
            self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}, after="lint"),
        )
        assert [(overlap.key, overlap.setting) for overlap in merge.overlaps] == [("audit", PackOverlap.WHOLE)]
        assert [item.key for item in merge.items] == ["plan", "build"]

    def test_overlaps_come_in_the_order_of_the_changes(self) -> None:
        merge = self.merge(
            self.a_base(plan={"tier": "small", "instructions": "Plan the work."}, lint={"tier": "medium"}),
            self.a_change(LayerOperation.REMOVE, "lint"),
            self.a_change(LayerOperation.CHANGE, "plan", {"tier": "medium"}),
        )
        assert [overlap.key for overlap in merge.overlaps] == ["lint", "plan"]

    def overlapping_changes(self) -> List[LayerChange]:
        return [
            self.a_change(LayerOperation.CHANGE, "build", {"tier": "large", "rounds": 3}),
            self.a_change(LayerOperation.REMOVE, "lint"),
        ]

    def settle(self, *choices: OverlapChoice) -> PackExtension:
        overlaps = [
            PackOverlap(key="build", setting="tier", base="medium", extension="large", offered="small"),
            PackOverlap(key="build", setting="rounds", base=2, extension=3, offered=4),
            PackOverlap(key="lint", setting=PackOverlap.WHOLE, offered={"tier": "medium"}),
        ]
        merge = PackMerge(items=[], overlaps=overlaps)
        extension = self.an_extension(*self.overlapping_changes())
        return ThreeWayPackMerge().settle(merge, extension, list(choices), "1.1.0")

    def test_keeping_the_extension_keeps_every_change_on_the_new_base(self) -> None:
        settled = self.settle(*[OverlapChoice.KEEP_EXTENSION] * 3)
        assert settled.changes == self.overlapping_changes()
        assert settled.base == "1.1.0"

    def test_taking_the_base_on_one_field_drops_only_that_field(self) -> None:
        settled = self.settle(OverlapChoice.TAKE_BASE, OverlapChoice.KEEP_EXTENSION, OverlapChoice.KEEP_EXTENSION)
        assert settled.changes == [
            self.a_change(LayerOperation.CHANGE, "build", {"rounds": 3}),
            self.a_change(LayerOperation.REMOVE, "lint"),
        ]

    def test_taking_the_base_on_a_whole_item_drops_its_change(self) -> None:
        settled = self.settle(OverlapChoice.KEEP_EXTENSION, OverlapChoice.KEEP_EXTENSION, OverlapChoice.TAKE_BASE)
        assert settled.changes == self.overlapping_changes()[:1]

    def test_taking_the_base_everywhere_leaves_no_change(self) -> None:
        settled = self.settle(*[OverlapChoice.TAKE_BASE] * 3)
        assert settled.changes == []
        assert settled.base == "1.1.0"

    def test_a_clean_merge_is_settled_with_no_choice(self) -> None:
        change = self.a_change(LayerOperation.CHANGE, "build", {"tier": "large"})
        merge = self.merge(self.a_base(lint={"tier": "medium"}), change)
        settled = ThreeWayPackMerge().settle(merge, self.an_extension(change), [], "1.1.0")
        assert settled == self.an_extension(change).with_base("1.1.0")

    def assert_the_kept_extension_resolves(self, offered: List[PackItem], *changes: LayerChange) -> PackExtension:
        """Keep the extension on every overlap: it must resolve on the newer base to the merge shown."""
        merge = self.merge(offered, *changes)
        choices = [OverlapChoice.KEEP_EXTENSION] * len(merge.overlaps)
        settled = ThreeWayPackMerge().settle(merge, self.an_extension(*changes), choices, "1.1.0")
        policy = LayerPolicy(operations=list(LayerOperation), appendable=["instructions"])
        resolved = LayerApplication().apply(offered, settled, policy)
        assert [(item.key, item.serialize_fields(item.fields)) for item in resolved] == [
            (item.key, item.serialize_fields(item.fields)) for item in merge.items
        ]
        return settled

    @pytest.mark.parametrize(
        ("operation", "fields"),
        [
            (LayerOperation.CHANGE, {"tier": "large"}),
            (LayerOperation.APPEND, {"instructions": "Name the risks."}),
            (LayerOperation.REPLACE, {"tier": "large"}),
            (LayerOperation.REMOVE, {}),
            (LayerOperation.OFF, {}),
        ],
    )
    def test_keeping_the_extension_on_a_removed_item_drops_its_change(
        self, operation: LayerOperation, fields: Dict[str, JsonValue]
    ) -> None:
        change = self.a_change(operation, "plan", fields)
        settled = self.assert_the_kept_extension_resolves(self.a_base(plan=None), change)
        assert settled.changes == []

    def test_keeping_an_item_added_after_a_removed_one_drops_it(self) -> None:
        change = self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}, after="lint")
        settled = self.assert_the_kept_extension_resolves(self.a_base(lint=None), change)
        assert settled.changes == []

    def test_keeping_an_item_both_added_replaces_the_one_of_the_base(self) -> None:
        change = self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}, after="plan")
        settled = self.assert_the_kept_extension_resolves(self.a_base(audit={"tier": "medium"}), change)
        assert settled.changes == [self.a_change(LayerOperation.REPLACE, "audit", {"tier": "small"})]

    def test_an_item_both_added_alike_is_left_to_the_base(self) -> None:
        change = self.a_change(LayerOperation.ADD, "audit", {"tier": "small"})
        settled = self.assert_the_kept_extension_resolves(self.a_base(audit={"tier": "small"}), change)
        assert settled.changes == []

    def test_an_item_both_added_that_may_not_be_replaced_is_left_to_the_base(self) -> None:
        change = self.a_change(LayerOperation.ADD, "audit", {"tier": "small"})
        offered = self.a_base(audit={"tier": "medium"})
        policy = LayerPolicy(operations=[LayerOperation.ADD])
        merger = ThreeWayPackMerge()
        merge = merger.merge(self.a_base(), self.an_extension(change), offered, policy)
        settled = merger.settle(merge, self.an_extension(change), [OverlapChoice.KEEP_EXTENSION], "1.1.0")
        assert self.fields_by_key(merge)["audit"] == {"tier": "medium"}
        assert settled.changes == []

    def test_keeping_an_append_drops_the_text_the_base_no_longer_holds(self) -> None:
        offered = self.a_base(plan={"tier": "large"})
        change = self.a_change(LayerOperation.APPEND, "plan", {"instructions": "Name the risks."})
        settled = self.assert_the_kept_extension_resolves(offered, change)
        assert settled.changes == []

    @pytest.mark.parametrize("count", [0, 2, 4])
    def test_a_wrong_number_of_choices_is_refused(self, count: int) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self.settle(*[OverlapChoice.KEEP_EXTENSION] * count)
