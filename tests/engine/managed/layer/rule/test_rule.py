from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.managed.layer.exception import SEPackLayerChangeError
from hscaffold.engine.managed.layer.rule.rule import RulePackLayering
from hscaffold.model.engine.managed.layer.base.base import PackBase
from hscaffold.model.engine.managed.layer.change.change import LayerChange
from hscaffold.model.engine.managed.layer.enums import LayerOperation
from hscaffold.model.engine.managed.layer.extension.extension import PackExtension
from hscaffold.model.module.rule.definition.definition import RuleDefinition
from hscaffold.model.module.rule.entry.entry import RuleEntry
from hscaffold.model.module.rule.pack.off.off import RuleOff
from hscaffold.model.module.rule.pack.rule.rule import RulePackRule


def a_rule(identifier: str = "RULE-1", statement: str = "A statement.") -> RulePackRule:
    return RulePackRule(
        entry=RuleEntry(id=identifier, title="A title", statement=statement),
        page=f"# {identifier}\n",
        definition=RuleDefinition.model_validate(
            {
                "id": identifier,
                "examples": {"broken": "a.py", "clean": "b.py"},
                "enforcers": [{"kind": "pattern", "what": "forbids it", "pattern": "TODO"}],
            }
        ),
    )


def fields_of(rule: RulePackRule) -> Dict[str, JsonValue]:
    return rule.model_dump(mode="json", by_alias=True)


def a_change(
    operation: LayerOperation,
    key: str,
    fields: Optional[Dict[str, JsonValue]] = None,
    reason: Optional[str] = None,
) -> LayerChange:
    return LayerChange.model_validate({"operation": operation, "key": key, "fields": fields or {}, "reason": reason})


def an_extension(changes: List[LayerChange], name: str = "team", extends: str = "base@>=1,<2") -> PackExtension:
    base = PackBase.model_validate(extends)
    return PackExtension(name=name, version="1.0", engine=">=1", extends=base, changes=changes)


def a_base() -> List[RulePackRule]:
    return [a_rule("RULE-1"), a_rule("RULE-2")]


class TestRulePackLayering:
    def test_the_operations_are_add_replace_and_off(self) -> None:
        assert RulePackLayering.OPERATIONS == (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.OFF)

    def test_each_rule_is_an_item_keyed_by_its_id_in_order(self) -> None:
        base = a_base()

        items = RulePackLayering().items(base, "base")

        assert [item.key for item in items] == ["RULE-1", "RULE-2"]
        assert [item.serialize_fields(item.fields) for item in items] == [fields_of(rule) for rule in base]
        assert [item.origin for item in items] == ["base", "base"]

    def test_the_policy_allows_its_operations_and_protects_no_rule(self) -> None:
        layering = RulePackLayering()

        policy = layering.policy(layering.items(a_base(), "base"))

        assert tuple(policy.operations) == RulePackLayering.OPERATIONS
        assert policy.settings == []
        assert policy.protected == []

    def test_a_rule_is_added_after_the_base_rules(self) -> None:
        added = a_rule("TEAM-1")
        extension = an_extension([a_change(LayerOperation.ADD, "TEAM-1", fields_of(added))])

        rules = RulePackLayering().apply(a_base(), "base", [extension])

        assert rules == [*a_base(), added]

    def test_a_replaced_rule_keeps_its_id_and_its_place(self) -> None:
        replacing = a_rule("RULE-1", "A stricter statement.")
        extension = an_extension([a_change(LayerOperation.REPLACE, "RULE-1", fields_of(replacing))])
        base = a_base()

        rules = RulePackLayering().apply(base, "base", [extension])

        assert rules == [replacing, a_rule("RULE-2")]
        assert rules[0].id == "RULE-1"
        assert base == a_base()

    def test_a_rule_turned_off_is_dropped_and_listed_with_its_reason(self) -> None:
        extension = an_extension([a_change(LayerOperation.OFF, "RULE-1", reason="We do not ship it.")])
        layering = RulePackLayering()

        rules = layering.apply(a_base(), "base", [extension])

        assert rules == [a_rule("RULE-2")]
        assert layering.off([extension]) == [RuleOff(rule="RULE-1", reason="We do not ship it.")]

    def test_off_lists_only_the_rules_turned_off_of_every_extension_in_order(self) -> None:
        lower = an_extension(
            [
                a_change(LayerOperation.ADD, "TEAM-1", fields_of(a_rule("TEAM-1"))),
                a_change(LayerOperation.OFF, "RULE-2", reason="First."),
            ],
            name="lower",
        )
        upper = an_extension(
            [a_change(LayerOperation.OFF, "TEAM-1", reason="Second.")], name="upper", extends="lower@>=1,<2"
        )
        layering = RulePackLayering()

        rules = layering.apply(a_base(), "base", [lower, upper])

        assert rules == [a_rule("RULE-1")]
        assert layering.off([lower, upper]) == [
            RuleOff(rule="RULE-2", reason="First."),
            RuleOff(rule="TEAM-1", reason="Second."),
        ]

    def test_an_extension_that_turns_nothing_off_lists_nothing(self) -> None:
        extension = an_extension([a_change(LayerOperation.ADD, "TEAM-1", fields_of(a_rule("TEAM-1")))])

        assert RulePackLayering().off([extension]) == []

    @pytest.mark.parametrize(
        ("operation", "fields"),
        [
            (LayerOperation.CHANGE, {"page": "# Changed\n"}),
            (LayerOperation.APPEND, {"page": "More."}),
            (LayerOperation.REMOVE, None),
        ],
    )
    def test_an_operation_a_rule_pack_does_not_allow_is_refused(
        self, operation: LayerOperation, fields: Optional[Dict[str, JsonValue]]
    ) -> None:
        extension = an_extension([a_change(operation, "RULE-1", fields)])

        with pytest.raises(SEPackLayerChangeError):
            RulePackLayering().apply(a_base(), "base", [extension])

    def test_a_replacing_rule_whose_id_differs_from_its_key_is_refused(self) -> None:
        extension = an_extension([a_change(LayerOperation.REPLACE, "RULE-1", fields_of(a_rule("RULE-9")))])

        with pytest.raises(SEPackLayerChangeError):
            RulePackLayering().apply(a_base(), "base", [extension])

    def test_an_added_rule_whose_id_differs_from_its_key_is_refused(self) -> None:
        extension = an_extension([a_change(LayerOperation.ADD, "TEAM-1", fields_of(a_rule("TEAM-2")))])

        with pytest.raises(SEPackLayerChangeError):
            RulePackLayering().apply(a_base(), "base", [extension])

    @pytest.mark.parametrize(
        "fields",
        [
            {"page": "# Only a page\n"},
            {**fields_of(a_rule("TEAM-1")), "page": " "},
            {**fields_of(a_rule("TEAM-1")), "colour": "red"},
        ],
    )
    def test_an_invalid_rule_is_refused(self, fields: Dict[str, JsonValue]) -> None:
        extension = an_extension([a_change(LayerOperation.ADD, "TEAM-1", fields)])

        with pytest.raises(SEPackLayerChangeError):
            RulePackLayering().apply(a_base(), "base", [extension])

    @pytest.mark.parametrize(
        "change",
        [
            a_change(LayerOperation.REPLACE, "RULE-1", fields_of(a_rule("RULE-1", "Ours."))),
            a_change(LayerOperation.OFF, "RULE-1", reason="Not for us."),
        ],
    )
    def test_a_base_change_to_a_rule_the_extension_replaced_or_turned_off_is_a_whole_overlap(
        self, change: LayerChange
    ) -> None:
        offered = [a_rule("RULE-1", "Theirs."), a_rule("RULE-2")]

        merge = RulePackLayering().merge(a_base(), an_extension([change]), offered, "base")

        assert [(overlap.key, overlap.setting) for overlap in merge.overlaps] == [("RULE-1", "*")]
        assert not merge.clean

    def test_an_overlapped_replacement_keeps_the_extensions_rule(self) -> None:
        ours = a_rule("RULE-1", "Ours.")
        extension = an_extension([a_change(LayerOperation.REPLACE, "RULE-1", fields_of(ours))])
        offered = [a_rule("RULE-1", "Theirs."), a_rule("RULE-2")]

        merge = RulePackLayering().merge(a_base(), extension, offered, "base")

        assert [item.serialize_fields(item.fields) for item in merge.items] == [
            fields_of(ours),
            fields_of(a_rule("RULE-2")),
        ]

    def test_changes_of_two_different_rules_both_survive_a_merge(self) -> None:
        ours = a_rule("RULE-1", "Ours.")
        theirs = a_rule("RULE-2", "Theirs.")
        extension = an_extension([a_change(LayerOperation.REPLACE, "RULE-1", fields_of(ours))])

        merge = RulePackLayering().merge(a_base(), extension, [a_rule("RULE-1"), theirs], "base")

        assert merge.clean
        assert [item.serialize_fields(item.fields) for item in merge.items] == [fields_of(ours), fields_of(theirs)]
