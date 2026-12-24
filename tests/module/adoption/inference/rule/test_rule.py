from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.inference.convention.convention import InferredConvention
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.inference.rule.rule import InferredRuleMaker


def a_convention(statement: str = "Tests sit beside the code", status: Optional[str] = None) -> InferredConvention:
    return InferredConvention.model_validate(
        {
            "statement": statement,
            "reason": "Seen in two files.",
            "evidence": [{"path": "src/a.py", "line": 3}, {"path": "src/b.py", "line": 12}],
            "status": status,
        }
    )


def a_rule(
    rule_id: str = "AR-01",
    statement: str = "Lines are at most 120 characters",
    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED,
) -> ExtractedRule:
    return ExtractedRule(
        id=rule_id,
        statement=statement,
        origin=ExtractedRuleOrigin.LINTER,
        status=status,
        sources=[RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", read_by="ruff")],
    )


def inferred_sources() -> List[RuleSource]:
    return [
        RuleSource(kind=RuleSourceKind.INFERRED, path="src/a.py", line_start=3, read_by="claude-code"),
        RuleSource(kind=RuleSourceKind.INFERRED, path="src/b.py", line_start=12, read_by="claude-code"),
    ]


class TestInferredRuleMaker:
    def test_a_convention_becomes_a_proposed_inferred_rule(self) -> None:
        maker = InferredRuleMaker("claude-code")

        rules = maker.make([a_convention()], [])

        assert len(rules) == 1
        assert rules[0].statement == "Tests sit beside the code"
        assert rules[0].origin == ExtractedRuleOrigin.INFERRED
        assert rules[0].status == ExtractedRuleStatus.PROPOSED
        assert rules[0].sources == inferred_sources()
        assert maker.label(rules[0]).endswith(" (Proposed)")

    def test_a_convention_claiming_to_be_confirmed_is_still_proposed(self) -> None:
        rules = InferredRuleMaker("claude-code").make([a_convention(status="confirmed")], [])

        assert rules[0].status == ExtractedRuleStatus.PROPOSED

    @pytest.mark.parametrize(
        "restatement",
        [
            "lines are at most 120 CHARACTERS",
            "Lines  are at   most 120 characters",
            "Lines are at most 120 characters.",
            "  LINES are\tat most 120 characters.  ",
        ],
    )
    def test_a_restated_rule_gains_the_sources_and_keeps_its_identity(self, restatement: str) -> None:
        existing = a_rule(status=ExtractedRuleStatus.CONFIRMED)

        rules = InferredRuleMaker("claude-code").make([a_convention(restatement)], [existing])

        assert len(rules) == 1
        assert rules[0].id == existing.id
        assert rules[0].statement == existing.statement
        assert rules[0].origin == existing.origin
        assert rules[0].status == existing.status
        assert rules[0].sources == [*existing.sources, *inferred_sources()]

    def test_the_given_rules_come_first_in_their_order(self) -> None:
        first = a_rule("AR-02", "Use tabs")
        second = a_rule("AR-01", "Use spaces")

        rules = InferredRuleMaker("claude-code").make([a_convention()], [first, second])

        assert rules[:2] == [first, second]
        assert [rule.id for rule in rules] == ["AR-02", "AR-01", "AR-03"]

    @pytest.mark.parametrize(
        ("existing_ids", "expected"),
        [
            ([], ["AR-01", "AR-02"]),
            (["AR-07"], ["AR-08", "AR-09"]),
            (["AR-07", "AR-03"], ["AR-08", "AR-09"]),
            (["AR-99"], ["AR-100", "AR-101"]),
        ],
    )
    def test_new_ids_follow_the_highest_existing_one(self, existing_ids: List[str], expected: List[str]) -> None:
        existing = [a_rule(rule_id, f"Rule {rule_id}") for rule_id in existing_ids]
        conventions = [a_convention("Use spaces"), a_convention("Name tests as sentences")]

        rules = InferredRuleMaker("claude-code").make(conventions, existing)

        assert [rule.id for rule in rules[len(existing) :]] == expected

    def test_the_given_rules_are_not_changed(self) -> None:
        existing = a_rule()
        given = [existing]

        InferredRuleMaker("claude-code").make([a_convention(existing.statement), a_convention()], given)

        assert given == [a_rule()]
        assert given[0] is existing

    @pytest.mark.parametrize(
        ("status", "expected"),
        [
            (ExtractedRuleStatus.PROPOSED, "Use spaces (Proposed)"),
            (ExtractedRuleStatus.CONFIRMED, "Use spaces"),
            (ExtractedRuleStatus.EDITED, "Use spaces"),
            (ExtractedRuleStatus.EXTRACTED, "Use spaces"),
            (ExtractedRuleStatus.REJECTED, "Use spaces"),
        ],
    )
    def test_only_a_proposed_rule_is_labelled_so(self, status: ExtractedRuleStatus, expected: str) -> None:
        assert InferredRuleMaker("claude-code").label(a_rule(statement="Use spaces", status=status)) == expected
