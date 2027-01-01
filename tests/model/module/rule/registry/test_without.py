from __future__ import annotations

from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.model.module.rule.registry.enforcement.enforcement import RuleEnforcement
from hscaffold.model.module.rule.registry.registry import EnforcementRegistry


def a_test(path: str = "tests/a.py") -> Enforcer:
    return Enforcer(kind=EnforcerKind.TEST, path=path, what="checks it")


class TestWithoutRule:
    def registry(self) -> EnforcementRegistry:
        return EnforcementRegistry(
            rules=[
                RuleEnforcement(rule_id="RULE-1", enforcers=[a_test("tests/a.py")]),
                RuleEnforcement(rule_id="RULE-2", enforcers=[a_test("tests/b.py")]),
                RuleEnforcement(rule_id="RULE-10", enforcers=[a_test("tests/c.py")]),
            ]
        )

    def test_the_rule_and_its_key_leave(self) -> None:
        result = self.registry().without_rule("RULE-2")

        assert "RULE-2" not in result.rule_ids
        assert result.enforcers("RULE-2") == []

    def test_the_other_rules_stay_in_order(self) -> None:
        result = self.registry().without_rule("RULE-2")

        assert [entry.rule_id for entry in result.rules] == ["RULE-1", "RULE-10"]
        assert result.enforcers("RULE-1") == [a_test("tests/a.py")]
        assert result.enforcers("RULE-10") == [a_test("tests/c.py")]

    def test_an_absent_rule_changes_nothing(self) -> None:
        registry = self.registry()

        assert registry.without_rule("RULE-3") == registry

    def test_the_first_registry_is_not_changed(self) -> None:
        registry = self.registry()

        registry.without_rule("RULE-1")

        assert [entry.rule_id for entry in registry.rules] == ["RULE-1", "RULE-2", "RULE-10"]
