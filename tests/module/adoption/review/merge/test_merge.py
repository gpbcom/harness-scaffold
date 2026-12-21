from __future__ import annotations

from typing import List, Optional

import pytest

from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.review.merge.merge import RuleMerge


class TestRuleMerge:
    def a_source(
        self,
        path: str,
        kind: RuleSourceKind = RuleSourceKind.AI_INSTRUCTION,
        tool: Optional[str] = None,
        setting: Optional[str] = None,
    ) -> RuleSource:
        return RuleSource(kind=kind, path=path, read_by="pack", tool=tool, setting=setting)

    def a_rule(
        self,
        rule_id: str,
        statement: str,
        sources: List[RuleSource],
        origin: ExtractedRuleOrigin = ExtractedRuleOrigin.INSTRUCTION,
        enforcers: Optional[List[str]] = None,
        conflicts_with: Optional[List[str]] = None,
    ) -> ExtractedRule:
        enforcer_list = enforcers or []
        return ExtractedRule(
            id=rule_id,
            statement=statement,
            origin=origin,
            sources=sources,
            enforcers=enforcer_list,
            enforced=bool(enforcer_list),
            conflicts_with=conflicts_with or [],
        )

    def test_one_rule_found_by_two_sources_becomes_one_rule_with_both_sources(self) -> None:
        first = self.a_rule("AR-01", "Lines at most 120.", [self.a_source("CLAUDE.md")])
        second = self.a_rule("AR-02", "Lines at most 120.", [self.a_source("AGENTS.md")])
        merged = RuleMerge().merge([first, second])
        assert len(merged) == 1
        assert merged[0].id == "AR-01"
        assert [source.path for source in merged[0].sources] == ["CLAUDE.md", "AGENTS.md"]

    def test_the_same_source_is_not_repeated(self) -> None:
        source = self.a_source("CLAUDE.md")
        first = self.a_rule("AR-01", "Use tabs.", [source])
        second = self.a_rule("AR-02", "Use tabs.", [source])
        merged = RuleMerge().merge([first, second])
        assert len(merged[0].sources) == 1

    def test_an_inferred_rule_that_restates_an_extracted_one_joins_it_and_keeps_its_origin_and_id(self) -> None:
        inferred = self.a_rule(
            "AR-01",
            "Lines at most 120.",
            [self.a_source("src/a.py", RuleSourceKind.INFERRED)],
            ExtractedRuleOrigin.INFERRED,
        )
        extracted = self.a_rule("AR-02", "lines at most 120", [self.a_source("CLAUDE.md")])
        merged = RuleMerge().merge([inferred, extracted])
        assert len(merged) == 1
        assert merged[0].id == "AR-02"
        assert merged[0].origin == ExtractedRuleOrigin.INSTRUCTION
        assert merged[0].statement == "lines at most 120"
        assert [source.path for source in merged[0].sources] == ["src/a.py", "CLAUDE.md"]

    def test_a_group_of_inferred_rules_keeps_the_first_one(self) -> None:
        first = self.a_rule("AR-03", "Name tests.", [self.a_source("a.py")], ExtractedRuleOrigin.INFERRED)
        second = self.a_rule("AR-04", "Name tests", [self.a_source("b.py")], ExtractedRuleOrigin.INFERRED)
        merged = RuleMerge().merge([first, second])
        assert [rule.id for rule in merged] == ["AR-03"]
        assert merged[0].origin == ExtractedRuleOrigin.INFERRED

    def test_the_merged_rule_keeps_the_status_language_and_original_statement_of_the_kept_rule(self) -> None:
        kept = ExtractedRule(
            id="AR-01",
            statement="Use spaces.",
            original_statement="Use spaces",
            origin=ExtractedRuleOrigin.INSTRUCTION,
            status=ExtractedRuleStatus.PROPOSED,
            sources=[self.a_source("CLAUDE.md")],
            language="python",
        )
        other = self.a_rule("AR-02", "use spaces", [self.a_source("AGENTS.md")])
        merged = RuleMerge().merge([kept, other])[0]
        assert merged.status == ExtractedRuleStatus.PROPOSED
        assert merged.language == "python"
        assert merged.original_statement == "Use spaces"

    def test_enforcers_are_united_and_enforced_is_true_when_any_rule_is(self) -> None:
        text = self.a_rule("AR-01", "Lines at most 120.", [self.a_source("CLAUDE.md")])
        ruff = self.a_rule(
            "AR-02",
            "Lines at most 120.",
            [self.a_source("pyproject.toml", RuleSourceKind.LINTER_CONFIG)],
            ExtractedRuleOrigin.LINTER,
            enforcers=["ruff"],
        )
        ci = self.a_rule(
            "AR-03",
            "Lines at most 120.",
            [self.a_source(".github/ci.yml", RuleSourceKind.CI)],
            ExtractedRuleOrigin.CI,
            enforcers=["ruff", "ci-lint"],
        )
        merged = RuleMerge().merge([text, ruff, ci])
        assert len(merged) == 1
        assert merged[0].enforcers == ["ruff", "ci-lint"]
        assert merged[0].enforced is True

    def test_two_rules_on_one_tool_and_setting_with_different_statements_conflict_and_stay(self) -> None:
        text = self.a_rule(
            "AR-01", "Lines at most 100.", [self.a_source("CLAUDE.md", tool="ruff", setting="line-length")]
        )
        ruff = self.a_rule(
            "AR-02",
            "Lines at most 120.",
            [self.a_source("pyproject.toml", RuleSourceKind.LINTER_CONFIG, "ruff", "line-length")],
            ExtractedRuleOrigin.LINTER,
        )
        merged = RuleMerge().merge([text, ruff])
        assert [rule.id for rule in merged] == ["AR-01", "AR-02"]
        assert merged[0].conflicts_with == ["AR-02"]
        assert merged[1].conflicts_with == ["AR-01"]

    def test_the_same_setting_of_two_tools_is_no_conflict(self) -> None:
        first = self.a_rule("AR-01", "Lines at most 100.", [self.a_source("a.toml", tool="ruff", setting="x")])
        second = self.a_rule("AR-02", "Lines at most 120.", [self.a_source("b.toml", tool="black", setting="x")])
        merged = RuleMerge().merge([first, second])
        assert [rule.conflicts_with for rule in merged] == [[], []]

    def test_conflicts_set_by_the_extractors_are_kept_and_never_merged(self) -> None:
        first = self.a_rule("AR-01", "Same text.", [self.a_source("a.md")], conflicts_with=["AR-02"])
        second = self.a_rule("AR-02", "Same text.", [self.a_source("b.md")], conflicts_with=["AR-01"])
        merged = RuleMerge().merge([first, second])
        assert [rule.id for rule in merged] == ["AR-01", "AR-02"]
        assert merged[0].conflicts_with == ["AR-02"]
        assert merged[1].conflicts_with == ["AR-01"]

    def test_ids_in_conflicts_with_are_remapped_to_the_merged_rule_and_sorted(self) -> None:
        first = self.a_rule("AR-01", "Same text.", [self.a_source("a.md")])
        second = self.a_rule("AR-02", "same text", [self.a_source("b.md")])
        third = self.a_rule("AR-03", "Other.", [self.a_source("c.md")], conflicts_with=["AR-02"])
        fourth = self.a_rule("AR-04", "Fourth.", [self.a_source("d.md")], conflicts_with=["AR-01"])
        merged = RuleMerge().merge([first, second, third, fourth])
        assert [rule.id for rule in merged] == ["AR-01", "AR-03", "AR-04"]
        assert merged[1].conflicts_with == ["AR-01"]
        assert merged[2].conflicts_with == ["AR-01"]

    def test_a_merged_rule_never_lists_its_own_id_as_a_conflict(self) -> None:
        first = self.a_rule("AR-01", "Same text.", [self.a_source("a.md")], conflicts_with=["AR-03"])
        second = self.a_rule("AR-02", "Same text.", [self.a_source("b.md")])
        third = self.a_rule("AR-03", "Same text.", [self.a_source("c.md")], conflicts_with=["AR-01"])
        merged = RuleMerge().merge([first, second, third])
        assert all(rule.id not in rule.conflicts_with for rule in merged)

    def test_the_input_order_is_kept(self) -> None:
        rules = [
            self.a_rule("AR-05", "Five.", [self.a_source("e.md")]),
            self.a_rule("AR-01", "One.", [self.a_source("a.md")]),
            self.a_rule("AR-03", "Three.", [self.a_source("c.md")]),
        ]
        assert RuleMerge().merge(rules) == rules

    def test_a_rule_with_no_match_is_returned_equal_to_itself(self) -> None:
        rule = self.a_rule("AR-01", "Alone.", [self.a_source("a.md")], enforcers=["ruff"])
        assert RuleMerge().merge([rule]) == [rule]

    def test_no_rule_gives_no_rule(self) -> None:
        assert RuleMerge().merge([]) == []

    def test_merge_is_idempotent(self) -> None:
        rules = [
            self.a_rule("AR-01", "Same text.", [self.a_source("a.md", tool="t", setting="s")]),
            self.a_rule("AR-02", "same text.", [self.a_source("b.md")], enforcers=["ruff"]),
            self.a_rule("AR-03", "Different.", [self.a_source("c.md", tool="t", setting="s")]),
        ]
        once = RuleMerge().merge(rules)
        assert RuleMerge().merge(once) == once

    @pytest.mark.parametrize(
        ("statement", "expected"),
        [
            ("Lines AT most 120.", "lines at most 120"),
            ("  lines \t at\n most   120  ", "lines at most 120"),
            ("Done..", "done."),
            ("plain", "plain"),
            ("", ""),
        ],
    )
    def test_normalise_folds_case_and_whitespace_and_drops_one_trailing_full_stop(
        self, statement: str, expected: str
    ) -> None:
        assert RuleMerge().normalise(statement) == expected
