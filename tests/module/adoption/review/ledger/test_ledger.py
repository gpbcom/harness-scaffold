from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.review.decision.exception import SEReviewDecisionInvalidEditedStatement
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.review.ledger.ledger import ReviewLedger


def a_rule(
    rule_id: str = "AR-01",
    statement: str = "Every function has a docstring.",
    status: ExtractedRuleStatus = ExtractedRuleStatus.EXTRACTED,
    original_statement: Optional[str] = None,
    conflicts_with: Optional[List[str]] = None,
) -> ExtractedRule:
    return ExtractedRule(
        id=rule_id,
        statement=statement,
        original_statement=original_statement,
        origin=ExtractedRuleOrigin.LINTER,
        status=status,
        sources=[
            RuleSource(kind=RuleSourceKind.LINTER_CONFIG, path="pyproject.toml", line_start=3, read_by="ruff"),
            RuleSource(kind=RuleSourceKind.CI, path=".github/ci.yml", line_start=9, read_by="github"),
        ],
        enforcers=["ruff"],
        enforced=True,
        conflicts_with=conflicts_with or [],
    )


def a_conflict_pair() -> List[ExtractedRule]:
    return [
        a_rule("AR-01", "Use tabs.", conflicts_with=["AR-02"]),
        a_rule("AR-02", "Use spaces."),
    ]


class TestReviewLedger:
    def test_a_new_ledger_holds_no_decision(self) -> None:
        assert ReviewLedger().decisions == {}
        assert ReviewLedger().saved() == []

    def test_decisions_given_at_construction_are_held_by_id(self) -> None:
        decision = ReviewDecision(id="AR-01", statement="Use tabs.", status=DecisionStatus.CONFIRMED)
        assert ReviewLedger([decision]).decisions == {"AR-01": decision}

    @pytest.mark.parametrize(
        ("original", "expected"),
        [(None, "Current text."), ("Extracted text.", "Extracted text.")],
    )
    def test_the_extracted_statement_is_the_original_when_set(self, original: Optional[str], expected: str) -> None:
        rule = a_rule(statement="Current text.", original_statement=original)
        assert ReviewLedger().extracted_statement(rule) == expected

    def test_a_confirmed_rule_gets_the_confirmed_status(self) -> None:
        rule = a_rule()
        applied = ReviewLedger().decide(rule, DecisionStatus.CONFIRMED)
        assert applied.status == ExtractedRuleStatus.CONFIRMED
        assert applied.statement == rule.statement
        assert applied.sources == rule.sources

    def test_a_rejected_rule_gets_the_rejected_status(self) -> None:
        assert ReviewLedger().decide(a_rule(), DecisionStatus.REJECTED).status == ExtractedRuleStatus.REJECTED

    def test_an_edited_rule_keeps_its_original_statement_and_sources(self) -> None:
        rule = a_rule()
        applied = ReviewLedger().decide(rule, DecisionStatus.EDITED, "Every public function has a docstring.")
        assert applied.status == ExtractedRuleStatus.EDITED
        assert applied.statement == "Every public function has a docstring."
        assert applied.original_statement == "Every function has a docstring."
        assert applied.id == rule.id
        assert applied.origin == rule.origin
        assert applied.sources == rule.sources
        assert applied.enforcers == rule.enforcers

    def test_an_edit_of_an_edited_rule_keeps_the_first_extracted_statement(self) -> None:
        ledger = ReviewLedger()
        first = ledger.decide(a_rule(), DecisionStatus.EDITED, "First edit.")
        second = ledger.decide(first, DecisionStatus.EDITED, "Second edit.")
        assert second.statement == "Second edit."
        assert second.original_statement == "Every function has a docstring."

    def test_applying_a_rule_without_a_decision_returns_it_unchanged(self) -> None:
        rule = a_rule(status=ExtractedRuleStatus.PROPOSED)
        assert ReviewLedger().apply(rule) == rule

    def test_a_recorded_decision_is_applied_to_a_fresh_rule(self) -> None:
        ledger = ReviewLedger()
        ledger.decide(a_rule(), DecisionStatus.CONFIRMED)
        assert ledger.apply(a_rule()).status == ExtractedRuleStatus.CONFIRMED
        assert ledger.is_decided(a_rule()) is True

    def test_a_rule_without_a_decision_is_not_decided(self) -> None:
        assert ReviewLedger().is_decided(a_rule()) is False
        assert ReviewLedger().decision_for(a_rule()) is None

    def test_a_decision_replaces_the_earlier_one_of_its_rule(self) -> None:
        ledger = ReviewLedger()
        ledger.decide(a_rule(), DecisionStatus.CONFIRMED)
        ledger.decide(a_rule(), DecisionStatus.REJECTED)
        assert [decision.status for decision in ledger.saved()] == [DecisionStatus.REJECTED]

    def test_a_decision_whose_statement_no_longer_matches_is_never_applied(self) -> None:
        ledger = ReviewLedger()
        ledger.decide(a_rule(), DecisionStatus.REJECTED)
        changed = a_rule(statement="Every class has a docstring.")
        assert ledger.decision_for(changed) is None
        assert ledger.is_decided(changed) is False
        assert ledger.apply(changed) == changed

    def test_a_stale_decision_is_kept_in_the_saved_decisions(self) -> None:
        ledger = ReviewLedger([ReviewDecision(id="AR-09", statement="Gone.", status=DecisionStatus.CONFIRMED)])
        assert [decision.id for decision in ledger.saved()] == ["AR-09"]

    def test_the_saved_decisions_are_sorted_by_id(self) -> None:
        ledger = ReviewLedger()
        for rule_id in ("AR-10", "AR-02", "AR-01"):
            ledger.decide(a_rule(rule_id), DecisionStatus.CONFIRMED)
        assert [decision.id for decision in ledger.saved()] == ["AR-01", "AR-02", "AR-10"]

    @pytest.mark.parametrize(
        "edited",
        ["", "   ", "x" * 201, "Use the token ghp_abcdefghijklmnopqrstuvwxyz0123456789ABCD here."],
        ids=["empty", "blank", "too-long", "secret"],
    )
    def test_an_invalid_edit_raises_and_records_nothing(self, edited: str) -> None:
        ledger = ReviewLedger()
        with pytest.raises(SEReviewDecisionInvalidEditedStatement):
            ledger.decide(a_rule(), DecisionStatus.EDITED, edited)
        assert ledger.saved() == []

    def test_an_invalid_edit_leaves_the_earlier_decision_in_place(self) -> None:
        ledger = ReviewLedger()
        ledger.decide(a_rule(), DecisionStatus.CONFIRMED)
        with pytest.raises(SEReviewDecisionInvalidEditedStatement):
            ledger.decide(a_rule(), DecisionStatus.EDITED, "")
        assert [decision.status for decision in ledger.saved()] == [DecisionStatus.CONFIRMED]

    def test_a_rejected_rule_is_not_accepted(self) -> None:
        ledger = ReviewLedger()
        rules = [a_rule("AR-01"), a_rule("AR-02")]
        ledger.decide(rules[0], DecisionStatus.REJECTED)
        ledger.decide(rules[1], DecisionStatus.CONFIRMED)
        assert [rule.id for rule in ledger.accepted(rules)] == ["AR-02"]

    def test_confirmed_and_edited_rules_are_accepted_in_input_order(self) -> None:
        ledger = ReviewLedger()
        rules = [a_rule("AR-03"), a_rule("AR-01"), a_rule("AR-02")]
        ledger.decide(rules[0], DecisionStatus.EDITED, "Edited.")
        ledger.decide(rules[1], DecisionStatus.CONFIRMED)
        assert [rule.id for rule in ledger.accepted(rules)] == ["AR-03", "AR-01"]
        assert ledger.accepted(rules)[0].statement == "Edited."

    @pytest.mark.parametrize("status", [ExtractedRuleStatus.EXTRACTED, ExtractedRuleStatus.PROPOSED])
    def test_an_undecided_rule_keeps_its_status_and_is_waiting(self, status: ExtractedRuleStatus) -> None:
        ledger = ReviewLedger()
        rule = a_rule(status=status)
        assert ledger.apply(rule).status == status
        assert ledger.accepted([rule]) == []
        assert ledger.waiting([rule]) == 1

    def test_only_the_undecided_rules_are_waiting(self) -> None:
        ledger = ReviewLedger()
        rules = [a_rule("AR-01"), a_rule("AR-02"), a_rule("AR-03")]
        ledger.decide(rules[0], DecisionStatus.CONFIRMED)
        ledger.decide(rules[1], DecisionStatus.REJECTED)
        assert ledger.waiting(rules) == 1

    def test_a_rule_with_a_stale_decision_is_waiting(self) -> None:
        ledger = ReviewLedger()
        ledger.decide(a_rule(), DecisionStatus.CONFIRMED)
        assert ledger.waiting([a_rule(statement="Changed.")]) == 1

    def test_a_conflict_pair_of_two_undecided_rules_is_unresolved(self) -> None:
        assert ReviewLedger().unresolved_conflicts(a_conflict_pair()) == [("AR-01", "AR-02")]

    def test_a_conflict_listed_by_the_higher_rule_is_a_pair_with_the_lower_id_first(self) -> None:
        rules = [a_rule("AR-01", "Use tabs."), a_rule("AR-02", "Use spaces.", conflicts_with=["AR-01"])]
        assert ReviewLedger().unresolved_conflicts(rules) == [("AR-01", "AR-02")]

    def test_a_conflict_listed_by_both_rules_is_one_pair(self) -> None:
        rules = [
            a_rule("AR-01", "Use tabs.", conflicts_with=["AR-02"]),
            a_rule("AR-02", "Use spaces.", conflicts_with=["AR-01"]),
        ]
        assert ReviewLedger().unresolved_conflicts(rules) == [("AR-01", "AR-02")]

    def test_the_unresolved_pairs_are_sorted(self) -> None:
        rules = [
            a_rule("AR-05", "E.", conflicts_with=["AR-04"]),
            a_rule("AR-04", "D."),
            a_rule("AR-02", "B.", conflicts_with=["AR-01"]),
            a_rule("AR-01", "A."),
        ]
        assert ReviewLedger().unresolved_conflicts(rules) == [("AR-01", "AR-02"), ("AR-04", "AR-05")]

    def test_a_conflict_with_one_rule_confirmed_only_stays_unresolved(self) -> None:
        ledger = ReviewLedger()
        rules = a_conflict_pair()
        ledger.decide(rules[0], DecisionStatus.CONFIRMED)
        assert ledger.unresolved_conflicts(rules) == [("AR-01", "AR-02")]
        assert ledger.accepted(rules) == []

    def test_picking_one_of_a_conflict_pair_resolves_it(self) -> None:
        ledger = ReviewLedger()
        rules = a_conflict_pair()
        ledger.decide(rules[0], DecisionStatus.CONFIRMED)
        ledger.decide(rules[1], DecisionStatus.REJECTED)
        assert ledger.unresolved_conflicts(rules) == []
        assert [rule.id for rule in ledger.accepted(rules)] == ["AR-01"]

    def test_rejecting_both_rules_of_a_conflict_pair_resolves_it(self) -> None:
        ledger = ReviewLedger()
        rules = a_conflict_pair()
        for rule in rules:
            ledger.decide(rule, DecisionStatus.REJECTED)
        assert ledger.unresolved_conflicts(rules) == []
        assert ledger.accepted(rules) == []

    def test_a_conflict_with_one_rejected_and_the_other_undecided_stays_unresolved(self) -> None:
        ledger = ReviewLedger()
        rules = a_conflict_pair()
        ledger.decide(rules[0], DecisionStatus.REJECTED)
        assert ledger.unresolved_conflicts(rules) == [("AR-01", "AR-02")]

    def test_an_edited_rule_picked_against_a_rejected_one_is_accepted(self) -> None:
        ledger = ReviewLedger()
        rules = a_conflict_pair()
        ledger.decide(rules[0], DecisionStatus.REJECTED)
        ledger.decide(rules[1], DecisionStatus.EDITED, "Use four spaces.")
        assert ledger.unresolved_conflicts(rules) == []
        assert [rule.statement for rule in ledger.accepted(rules)] == ["Use four spaces."]

    def test_a_conflict_with_an_absent_rule_is_not_a_pair(self) -> None:
        assert ReviewLedger().unresolved_conflicts([a_rule("AR-01", conflicts_with=["AR-07"])]) == []
