from __future__ import annotations

from typing import List, Optional

from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.pipeline.join.join import RuleJoin


class TestRuleJoin:
    def a_rule(
        self,
        number: int,
        origin: ExtractedRuleOrigin,
        kind: RuleSourceKind,
        tool: Optional[str],
        enforcer: str,
        enforced: bool = False,
    ) -> ExtractedRule:
        return ExtractedRule(
            id=f"AR-{number:02d}",
            statement=f"Rule {number}.",
            origin=origin,
            sources=[RuleSource(kind=kind, path=f"file-{number}", read_by="pack", tool=tool)],
            enforcers=[enforcer] if enforcer else [],
            enforced=enforced,
        )

    def a_linter_rule(self, number: int, tool: Optional[str]) -> ExtractedRule:
        return self.a_rule(number, ExtractedRuleOrigin.LINTER, RuleSourceKind.LINTER_CONFIG, tool, "")

    def a_ci_rule(self, number: int, tool: Optional[str]) -> ExtractedRule:
        return self.a_rule(number, ExtractedRuleOrigin.CI, RuleSourceKind.CI, tool, "ci job lint", True)

    def test_a_ci_rule_of_the_same_tool_joins_the_linter_rule(self) -> None:
        linter, ci = self.a_linter_rule(1, "ruff"), self.a_ci_rule(2, "ruff")
        joined = RuleJoin().join([linter], [ci])
        assert len(joined) == 1
        assert joined[0].id == "AR-01"
        assert joined[0].origin == ExtractedRuleOrigin.LINTER
        assert joined[0].statement == linter.statement
        assert joined[0].sources == linter.sources + ci.sources
        assert joined[0].enforcers == ["ci job lint"]
        assert joined[0].enforced is True

    def test_the_enforcers_of_both_rules_are_kept_without_a_duplicate(self) -> None:
        linter = self.a_rule(1, ExtractedRuleOrigin.LINTER, RuleSourceKind.LINTER_CONFIG, "ruff", "pre-commit", True)
        ci = self.a_rule(2, ExtractedRuleOrigin.CI, RuleSourceKind.CI, "ruff", "pre-commit", True)
        other = self.a_rule(3, ExtractedRuleOrigin.CI, RuleSourceKind.CI, "ruff", "ci job lint", True)
        assert RuleJoin().join([linter], [ci])[0].enforcers == ["pre-commit"]
        assert RuleJoin().join([linter], [ci, other])[0].enforcers == ["pre-commit", "ci job lint"]

    def test_a_ci_rule_of_another_tool_is_added_as_it_is(self) -> None:
        linter, ci = self.a_linter_rule(1, "ruff"), self.a_ci_rule(2, "mypy")
        assert RuleJoin().join([linter], [ci]) == [linter, ci]

    def test_a_ci_rule_without_a_tool_is_added_as_it_is(self) -> None:
        linter, ci = self.a_linter_rule(1, "ruff"), self.a_ci_rule(2, None)
        assert RuleJoin().join([linter], [ci]) == [linter, ci]

    def test_a_rule_of_another_origin_is_never_merged(self) -> None:
        linter = self.a_linter_rule(1, "ruff")
        hook = self.a_rule(2, ExtractedRuleOrigin.HOOK, RuleSourceKind.HOOK, "ruff", "hook", True)
        assert RuleJoin().join([linter], [hook]) == [linter, hook]

    def test_a_ci_rule_is_never_joined_to_a_ci_rule(self) -> None:
        first, second = self.a_ci_rule(1, "ruff"), self.a_ci_rule(2, "ruff")
        assert RuleJoin().join([first], [second]) == [first, second]

    def test_the_order_of_the_rules_is_kept(self) -> None:
        rules = [self.a_linter_rule(1, "mypy"), self.a_linter_rule(2, "ruff"), self.a_linter_rule(3, "pytest")]
        found = [self.a_ci_rule(4, "ruff"), self.a_ci_rule(5, "black")]
        joined: List[ExtractedRule] = RuleJoin().join(rules, found)
        assert [rule.id for rule in joined] == ["AR-01", "AR-02", "AR-03", "AR-05"]
        assert len(joined[1].sources) == 2

    def test_two_ci_rules_of_one_tool_join_the_same_linter_rule(self) -> None:
        linter = self.a_linter_rule(1, "ruff")
        joined = RuleJoin().join([linter], [self.a_ci_rule(2, "ruff"), self.a_ci_rule(3, "ruff")])
        assert len(joined) == 1
        assert len(joined[0].sources) == 3

    def test_nothing_gives_nothing(self) -> None:
        assert RuleJoin().join([], []) == []
