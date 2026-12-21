from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.linter.merge.merge import SettingMerge


def a_rule(
    number: int, statement: str, path: str, language: Optional[str] = "python", enforcers: Optional[List[str]] = None
) -> ExtractedRule:
    enforcers = [] if enforcers is None else enforcers
    return ExtractedRule(
        id=f"AR-{number:02d}",
        statement=statement,
        origin=ExtractedRuleOrigin.LINTER,
        status=ExtractedRuleStatus.EXTRACTED,
        sources=[RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path=path, line_start=number, read_by="python")],
        enforcers=enforcers,
        enforced=bool(enforcers),
        language=language,
    )


class TestSettingMerge:
    def test_two_rules_with_the_same_language_and_statement_become_one_with_both_sources(self) -> None:
        first = a_rule(1, "Lines are at most 88 characters", "pyproject.toml")
        second = a_rule(2, "Lines are at most 88 characters", ".editorconfig")
        merged = SettingMerge().merge([first, second])
        assert len(merged) == 1
        assert merged[0].id == "AR-01"
        assert [source.path for source in merged[0].sources] == ["pyproject.toml", ".editorconfig"]

    def test_both_enforcers_are_kept_in_order_and_the_rule_is_enforced(self) -> None:
        first = a_rule(1, "Same", "a.toml", enforcers=["a.toml line 1: ruff"])
        second = a_rule(2, "Same", "b.toml", enforcers=["b.toml line 2: ruff"])
        merged = SettingMerge().merge([first, second])[0]
        assert merged.enforcers == ["a.toml line 1: ruff", "b.toml line 2: ruff"]
        assert merged.enforced is True

    def test_a_rule_with_no_enforcer_beside_an_enforced_one_gives_an_enforced_rule(self) -> None:
        merged = SettingMerge().merge(
            [a_rule(1, "Same", "a.toml"), a_rule(2, "Same", "b.toml", enforcers=["b.toml line 2: ruff"])]
        )
        assert merged[0].enforced is True

    def test_different_statements_stay_apart(self) -> None:
        merged = SettingMerge().merge([a_rule(1, "One", "a.toml"), a_rule(2, "Two", "a.toml")])
        assert [rule.statement for rule in merged] == ["One", "Two"]

    def test_the_same_statement_in_two_languages_stays_apart(self) -> None:
        merged = SettingMerge().merge([a_rule(1, "Same", "a.toml"), a_rule(2, "Same", "b.json", language="typescript")])
        assert [rule.language for rule in merged] == ["python", "typescript"]

    def test_the_order_of_first_appearance_is_kept(self) -> None:
        rules = [a_rule(1, "B", "a.toml"), a_rule(2, "A", "a.toml"), a_rule(3, "B", "b.toml")]
        merged = SettingMerge().merge(rules)
        assert [rule.statement for rule in merged] == ["B", "A"]

    def test_a_duplicate_source_or_enforcer_is_dropped(self) -> None:
        first = a_rule(1, "Same", "a.toml", enforcers=["a.toml line 1: ruff"])
        merged = SettingMerge().merge([first, first])
        assert len(merged[0].sources) == 1
        assert merged[0].enforcers == ["a.toml line 1: ruff"]

    def test_nothing_gives_nothing(self) -> None:
        assert SettingMerge().merge([]) == []
