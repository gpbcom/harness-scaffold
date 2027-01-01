from __future__ import annotations

# Standard library imports
import json
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.exception import (
    SEEnforcementRegistryInvalidRules,
    SEInvalidEnforcementRegistryException,
)
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry
from hscaffold.module.rule.enforcer.registry.file import EnforcementRegistryFile


def a_test(path: str = "tests/a.py", what: str = "checks it") -> Enforcer:
    return Enforcer(kind=EnforcerKind.TEST, path=path, what=what)


def a_hook(path: str = "hooks/a.py", what: str = "guards it") -> Enforcer:
    return Enforcer(kind=EnforcerKind.HOOK, path=path, what=what)


class TestEnforcementRegistry:
    def test_defaults(self) -> None:
        registry = EnforcementRegistry()

        assert registry.rules == []
        assert registry.rule_ids == []

    def test_full_valid_construction(self) -> None:
        registry = EnforcementRegistry.model_validate(
            {
                "rules": {
                    "RULE-2": [a_test()],
                    "RULE-1": [{"kind": "hook", "path": "hooks/a.py", "what": "guards it"}],
                }
            }
        )

        assert registry.rules == [
            RuleEnforcement(rule_id="RULE-2", enforcers=[a_test()]),
            RuleEnforcement(rule_id="RULE-1", enforcers=[a_hook()]),
        ]
        assert registry.rule_ids == ["RULE-1", "RULE-2"]
        assert registry.enforcers("RULE-1") == [a_hook()]
        assert registry.enforcers("RULE-2") == [a_test()]

    def test_none_becomes_the_default(self) -> None:
        assert EnforcementRegistry.model_validate({"rules": None}).rules == []

    @pytest.mark.parametrize(
        "value",
        [
            "RULE-1",
            5,
            True,
            ["RULE-1"],
            {"rule-1": []},
            {"RULE1": []},
            {"RULE-0": []},
            {"": []},
            {"RULE-1": 5},
            {"RULE-1": "a"},
            {"RULE-1": [5]},
            {"RULE-1": [{"kind": "nope", "path": "a.py", "what": "x"}]},
            {"RULE-1": [{"kind": "test", "path": "/abs.py", "what": "x"}]},
            {"RULE-1": [{"kind": "test", "path": "a.py", "what": "x", "extra": 1}]},
            [5],
            [{"rule_id": "rule-1", "enforcers": []}],
            [{"rule_id": "", "enforcers": []}],
            [{"rule_id": "RULE-1", "enforcers": 5}],
            [{"rule_id": "RULE-1", "enforcers": [{"kind": "nope", "path": "a.py", "what": "x"}]}],
            [{"rule_id": "RULE-1", "enforcers": []}, {"rule_id": "RULE-1", "enforcers": []}],
        ],
    )
    def test_rejects_bad_values(self, value: JsonValue) -> None:
        data: Dict[str, JsonValue] = {"rules": value}

        with pytest.raises(SEEnforcementRegistryInvalidRules):
            EnforcementRegistry.model_validate(data)

    def test_the_exception_of_a_bad_item_is_kept_as_the_cause(self) -> None:
        data: Dict[str, JsonValue] = {"rules": {"RULE-1": [{"kind": "nope", "path": "a.py", "what": "x"}]}}

        with pytest.raises(SEEnforcementRegistryInvalidRules) as caught:
            EnforcementRegistry.model_validate(data)

        assert isinstance(caught.value.__cause__, SEInvalidModelException)

    @pytest.mark.parametrize("exception", [SEEnforcementRegistryInvalidRules])
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidEnforcementRegistryException)
        assert issubclass(SEInvalidEnforcementRegistryException, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            EnforcementRegistry.model_validate({"rules": {}, "colour": "red"})

    def test_the_model_is_frozen(self) -> None:
        registry = EnforcementRegistry()

        with pytest.raises(ValidationError):
            registry.rules = []

    def test_round_trip(self) -> None:
        registry = EnforcementRegistry(
            rules=[RuleEnforcement(rule_id="RULE-1", enforcers=[a_test(), a_hook()]), RuleEnforcement(rule_id="RULE-3")]
        )

        assert EnforcementRegistry.model_validate(registry.model_dump()) == registry
        assert EnforcementRegistry.model_validate_json(registry.model_dump_json()) == registry

    def test_entries_and_their_mappings_are_accepted(self) -> None:
        entry = RuleEnforcement(rule_id="RULE-2", enforcers=[a_test()])
        mapping = {"rule_id": "RULE-1", "enforcers": [a_hook().model_dump(mode="json")]}

        registry = EnforcementRegistry.model_validate({"rules": [entry, mapping]})

        assert registry.rules == [entry, RuleEnforcement(rule_id="RULE-1", enforcers=[a_hook()])]

    def test_the_rules_are_dumped_as_a_mapping_in_their_order(self) -> None:
        registry = EnforcementRegistry(
            rules=[RuleEnforcement(rule_id="RULE-2", enforcers=[a_test()]), RuleEnforcement(rule_id="RULE-1")]
        )
        expected = {"rules": {"RULE-2": [a_test().model_dump(mode="json")], "RULE-1": []}}
        text = json.dumps(expected, separators=(",", ":"))

        assert registry.model_dump_json() == text
        assert json.dumps(registry.model_dump(mode="json", by_alias=True), separators=(",", ":")) == text
        assert list(registry.model_dump()["rules"]) == ["RULE-2", "RULE-1"]
        assert registry.model_dump()["rules"]["RULE-2"] == [a_test().model_dump()]

    def test_an_enforcement_json_registry_is_read_and_written_back_unchanged(self) -> None:
        data = {
            "rules": {
                "RULE-2": [{"kind": "test", "path": "tests/a.py", "what": "checks it"}],
                "TKT-1": [
                    {"kind": "hook", "path": "hooks/a.py", "what": "guards it"},
                    {"kind": "agent", "path": "agents/reviewer.md", "what": "reads it"},
                ],
            }
        }
        text = json.dumps(data, indent=EnforcementRegistryFile.INDENT) + "\n"
        file = EnforcementRegistryFile()

        registry = file.parse(text, "enforcement.json")

        assert [entry.rule_id for entry in registry.rules] == ["RULE-2", "TKT-1"]
        assert file.render(registry) == text

    def test_with_enforcer_keeps_the_order_of_the_rules(self) -> None:
        registry = EnforcementRegistry(rules=[RuleEnforcement(rule_id="RULE-2"), RuleEnforcement(rule_id="RULE-1")])

        changed = registry.with_enforcer("RULE-2", a_test()).with_enforcer("RULE-3", a_hook())

        assert [entry.rule_id for entry in changed.rules] == ["RULE-2", "RULE-1", "RULE-3"]

    def test_rule_ids_sort_the_number_as_a_number(self) -> None:
        registry = EnforcementRegistry(
            rules=[
                RuleEnforcement(rule_id="RULE-10"),
                RuleEnforcement(rule_id="RULE-2"),
                RuleEnforcement(rule_id="RULE-1"),
            ]
        )

        assert registry.rule_ids == ["RULE-1", "RULE-2", "RULE-10"]

    def test_rule_ids_sort_by_prefix_first(self) -> None:
        registry = EnforcementRegistry(
            rules=[
                RuleEnforcement(rule_id="TKT-1"),
                RuleEnforcement(rule_id="RULE-9"),
                RuleEnforcement(rule_id="AAA-30"),
            ]
        )

        assert registry.rule_ids == ["AAA-30", "RULE-9", "TKT-1"]

    def test_enforcers_of_an_absent_rule_is_empty(self) -> None:
        assert EnforcementRegistry().enforcers("RULE-1") == []

    def test_with_enforcer_adds_a_rule(self) -> None:
        registry = EnforcementRegistry().with_enforcer("RULE-1", a_test())

        assert registry.enforcers("RULE-1") == [a_test()]

    def test_with_enforcer_appends_in_the_order_added(self) -> None:
        registry = EnforcementRegistry().with_enforcer("RULE-1", a_test("tests/b.py"))
        registry = registry.with_enforcer("RULE-1", a_test("tests/a.py"))
        registry = registry.with_enforcer("RULE-1", a_hook("tests/b.py"))

        assert registry.enforcers("RULE-1") == [a_test("tests/b.py"), a_test("tests/a.py"), a_hook("tests/b.py")]

    def test_with_enforcer_replaces_the_same_kind_and_path_in_place(self) -> None:
        registry = EnforcementRegistry().with_enforcer("RULE-1", a_test("tests/a.py", "old"))
        registry = registry.with_enforcer("RULE-1", a_hook("hooks/a.py"))
        registry = registry.with_enforcer("RULE-1", a_test("tests/a.py", "new"))

        assert registry.enforcers("RULE-1") == [a_test("tests/a.py", "new"), a_hook("hooks/a.py")]

    def test_the_same_call_twice_gives_an_equal_registry(self) -> None:
        once = EnforcementRegistry().with_enforcer("RULE-1", a_test())
        twice = once.with_enforcer("RULE-1", a_test())

        assert twice == once
        assert twice.model_dump_json() == once.model_dump_json()

    def test_with_enforcer_leaves_the_original_unchanged(self) -> None:
        original = EnforcementRegistry(rules=[RuleEnforcement(rule_id="RULE-1", enforcers=[a_test()])])

        original.with_enforcer("RULE-1", a_hook())

        assert original.enforcers("RULE-1") == [a_test()]

    def test_without_path_drops_the_enforcers_of_that_path(self) -> None:
        registry = EnforcementRegistry(
            rules=[RuleEnforcement(rule_id="RULE-1", enforcers=[a_test("tests/a.py"), a_hook("hooks/a.py")])]
        )

        assert registry.without_path("RULE-1", "tests/a.py").enforcers("RULE-1") == [a_hook("hooks/a.py")]

    def test_without_path_reads_backslashes_as_slashes(self) -> None:
        registry = EnforcementRegistry(rules=[RuleEnforcement(rule_id="RULE-1", enforcers=[a_test("tests/a.py")])])

        assert registry.without_path("RULE-1", "tests\\a.py").enforcers("RULE-1") == []

    def test_without_path_keeps_an_empty_list_for_the_rule(self) -> None:
        registry = EnforcementRegistry(rules=[RuleEnforcement(rule_id="RULE-1", enforcers=[a_test("tests/a.py")])])

        assert registry.without_path("RULE-1", "tests/a.py").rules == [RuleEnforcement(rule_id="RULE-1")]

    def test_without_path_leaves_other_rules_alone(self) -> None:
        registry = EnforcementRegistry(
            rules=[
                RuleEnforcement(rule_id="RULE-1", enforcers=[a_test("tests/a.py")]),
                RuleEnforcement(rule_id="RULE-2", enforcers=[a_test("tests/a.py")]),
            ]
        )

        assert registry.without_path("RULE-1", "tests/a.py").enforcers("RULE-2") == [a_test("tests/a.py")]

    def test_without_path_twice_changes_nothing_more(self) -> None:
        registry = EnforcementRegistry(rules=[RuleEnforcement(rule_id="RULE-1", enforcers=[a_test("tests/a.py")])])
        once = registry.without_path("RULE-1", "tests/a.py")

        assert once.without_path("RULE-1", "tests/a.py") == once
