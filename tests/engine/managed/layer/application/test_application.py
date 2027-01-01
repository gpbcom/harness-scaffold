from __future__ import annotations

from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.engine.managed.layer.application.application import LayerApplication
from hscaffold.engine.managed.layer.exception import (
    SEPackLayerChangeError,
    SEPackLayerControlError,
    SEPackLayerError,
)
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.engine.managed.layer.item.item import PackItem
from hscaffold.model.engine.managed.layer.policy.policy import LayerPolicy


class TestLayerApplication:
    @staticmethod
    def a_base() -> List[PackItem]:
        return [
            PackItem.model_validate(
                {"key": "plan", "fields": {"tier": "large", "instructions": "Plan the work."}, "origin": "default"}
            ),
            PackItem.model_validate({"key": "build", "fields": {"tier": "medium", "rounds": 2}, "origin": "default"}),
            PackItem.model_validate({"key": "review", "fields": {"tier": "large"}, "origin": "default"}),
        ]

    @staticmethod
    def a_policy(
        operations: Optional[List[LayerOperation]] = None, settings: Optional[List[str]] = None
    ) -> LayerPolicy:
        return LayerPolicy(
            operations=list(LayerOperation) if operations is None else operations,
            settings=[] if settings is None else settings,
            appendable=["instructions", "rounds", "extra"],
            protected=["review"],
        )

    @staticmethod
    def an_extension(*changes: LayerChange) -> PackExtension:
        return PackExtension(
            name="team",
            version="1.0.0",
            engine=">=1",
            extends=PackBase.model_validate("default@>=1,<2"),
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

    def apply(self, *changes: LayerChange) -> List[PackItem]:
        return LayerApplication().apply(self.a_base(), self.an_extension(*changes), self.a_policy())

    def test_an_extension_without_changes_gives_the_base(self) -> None:
        assert self.apply() == self.a_base()

    def test_an_added_item_goes_to_the_end_when_no_after_is_given(self) -> None:
        items = self.apply(self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}))
        assert [item.key for item in items] == ["plan", "build", "review", "audit"]
        assert items[-1] == PackItem.model_validate({"key": "audit", "fields": {"tier": "small"}, "origin": "team"})

    def test_an_added_item_follows_the_item_named_after(self) -> None:
        items = self.apply(self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}, after="plan"))
        assert [item.key for item in items] == ["plan", "audit", "build", "review"]

    def test_an_item_can_be_added_after_one_the_extension_added(self) -> None:
        items = self.apply(
            self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}, after="plan"),
            self.a_change(LayerOperation.ADD, "lint", {"tier": "small"}, after="audit"),
        )
        assert [item.key for item in items] == ["plan", "audit", "lint", "build", "review"]

    def test_a_replaced_item_holds_only_the_new_fields(self) -> None:
        items = self.apply(self.a_change(LayerOperation.REPLACE, "build", {"tier": "small"}))
        assert items[1] == PackItem.model_validate({"key": "build", "fields": {"tier": "small"}, "origin": "team"})

    def test_a_changed_item_keeps_the_fields_the_change_leaves_out(self) -> None:
        items = self.apply(self.a_change(LayerOperation.CHANGE, "build", {"tier": "small", "lenses": 3}))
        assert items[1] == PackItem.model_validate(
            {"key": "build", "fields": {"tier": "small", "rounds": 2, "lenses": 3}, "origin": "team"}
        )

    def test_appended_text_follows_the_text_of_the_base_after_a_blank_line(self) -> None:
        items = self.apply(self.a_change(LayerOperation.APPEND, "plan", {"instructions": "Name the risks."}))
        assert LayerApplication.APPEND_SEPARATOR == "\n\n"
        assert items[0] == PackItem.model_validate(
            {
                "key": "plan",
                "fields": {"tier": "large", "instructions": "Plan the work.\n\nName the risks."},
                "origin": "team",
            }
        )

    @pytest.mark.parametrize("operation", [LayerOperation.REMOVE, LayerOperation.OFF])
    def test_a_removed_or_turned_off_item_is_dropped(self, operation: LayerOperation) -> None:
        items = self.apply(self.a_change(operation, "build"))
        assert [item.key for item in items] == ["plan", "review"]

    def test_only_the_items_touched_take_the_origin_of_the_extension(self) -> None:
        items = self.apply(
            self.a_change(LayerOperation.CHANGE, "build", {"tier": "small"}),
            self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}),
        )
        assert [item.origin for item in items] == ["default", "team", "default", "team"]

    def test_the_base_given_is_left_as_it_was(self) -> None:
        base = self.a_base()
        extension = self.an_extension(
            self.a_change(LayerOperation.CHANGE, "build", {"tier": "small"}),
            self.a_change(LayerOperation.REMOVE, "plan"),
        )
        LayerApplication().apply(base, extension, self.a_policy())
        assert base == self.a_base()

    def test_an_operation_the_policy_does_not_allow_is_refused(self) -> None:
        extension = self.an_extension(self.a_change(LayerOperation.REMOVE, "build"))
        with pytest.raises(SEPackLayerChangeError):
            LayerApplication().apply(self.a_base(), extension, self.a_policy(operations=[LayerOperation.ADD]))

    def test_an_item_the_base_already_holds_cannot_be_added(self) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self.apply(self.a_change(LayerOperation.ADD, "build", {"tier": "small"}))

    @pytest.mark.parametrize(
        ("operation", "fields"),
        [
            (LayerOperation.APPEND, {"instructions": "More."}),
            (LayerOperation.CHANGE, {"tier": "small"}),
            (LayerOperation.OFF, {}),
            (LayerOperation.REMOVE, {}),
            (LayerOperation.REPLACE, {"tier": "small"}),
        ],
    )
    def test_a_change_of_an_item_the_base_lacks_is_refused(
        self, operation: LayerOperation, fields: Dict[str, JsonValue]
    ) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self.apply(self.a_change(operation, "deploy", fields))

    def test_an_item_cannot_be_added_after_one_the_base_lacks(self) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self.apply(self.a_change(LayerOperation.ADD, "audit", {"tier": "small"}, after="deploy"))

    def test_a_field_outside_the_settings_of_the_policy_cannot_be_changed(self) -> None:
        extension = self.an_extension(self.a_change(LayerOperation.CHANGE, "build", {"instructions": "Build."}))
        with pytest.raises(SEPackLayerChangeError):
            LayerApplication().apply(self.a_base(), extension, self.a_policy(settings=["tier", "rounds"]))

    def test_a_field_among_the_settings_of_the_policy_can_be_changed(self) -> None:
        extension = self.an_extension(self.a_change(LayerOperation.CHANGE, "build", {"rounds": 3}))
        items = LayerApplication().apply(self.a_base(), extension, self.a_policy(settings=["tier", "rounds"]))
        assert items[1].serialize_fields(items[1].fields) == {"tier": "medium", "rounds": 3}

    @pytest.mark.parametrize(
        ("key", "field"),
        [("plan", "tier"), ("build", "rounds"), ("plan", "extra")],
        ids=["not-appendable", "base-value-not-text", "base-lacks-the-field"],
    )
    def test_text_that_cannot_be_appended_is_refused(self, key: str, field: str) -> None:
        with pytest.raises(SEPackLayerChangeError):
            self.apply(self.a_change(LayerOperation.APPEND, key, {field: "More."}))

    @pytest.mark.parametrize(
        ("operation", "fields"),
        [(LayerOperation.OFF, {}), (LayerOperation.REMOVE, {}), (LayerOperation.REPLACE, {"tier": "small"})],
    )
    def test_a_control_of_the_person_cannot_be_removed_or_replaced(
        self, operation: LayerOperation, fields: Dict[str, JsonValue]
    ) -> None:
        with pytest.raises(SEPackLayerControlError):
            self.apply(self.a_change(operation, "review", fields))

    def test_each_refusal_is_a_layering_error(self) -> None:
        with pytest.raises(SEPackLayerError):
            self.apply(self.a_change(LayerOperation.REMOVE, "review"))
