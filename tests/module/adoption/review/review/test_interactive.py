from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.review.outcome.outcome import ReviewOutcome
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.adoption.review.interaction.interaction import ReviewInteraction
from hscaffold.module.adoption.review.review import RuleReview
from hscaffold.module.adoption.review.view.view import ReviewView
from tests.module.adoption.review.review.helpers import (
    a_decision,
    a_rule,
    conflicting_rules,
    console_for,
    save_decisions,
    three_rules,
)


class TestInteractiveReview:
    def test_a_confirmed_summary_gives_the_accepted_rules_and_a_saved_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        console, _ = console_for(monkeypatch, ["c", "c", "n", "y"])
        outcome = RuleReview(tmp_path, console).review(three_rules())
        assert outcome.cancelled is False
        assert [rule.id for rule in outcome.accepted] == ["AR-01", "AR-02"]
        assert outcome.waiting_items == 1
        assert len(ReviewFile(tmp_path).read()) == 2

    def test_a_rejected_rule_is_not_in_the_accepted_rules(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        console, _ = console_for(monkeypatch, ["c", "r", "c", "y"])
        outcome = RuleReview(tmp_path, console).review(three_rules())
        assert [rule.id for rule in outcome.accepted] == ["AR-01", "AR-03"]
        statuses = {rule.id: rule.status for rule in outcome.rules}
        assert statuses["AR-02"] == ExtractedRuleStatus.REJECTED
        assert "AR-02" not in [rule.id for rule in outcome.accepted]

    def test_an_edited_rule_is_accepted_with_its_new_statement(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        console, _ = console_for(monkeypatch, ["e", "Use tabs.", "y"])
        outcome = RuleReview(tmp_path, console).review([a_rule(1)])
        assert [rule.statement for rule in outcome.accepted] == ["Use tabs."]
        assert outcome.accepted[0].status == ExtractedRuleStatus.EDITED

    def test_the_saved_decisions_are_shown_and_only_the_undecided_rules_are_asked_about(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rules = [a_rule(1), a_rule(2)]
        save_decisions(tmp_path, [a_decision(rules[0], DecisionStatus.CONFIRMED)])
        console, out = console_for(monkeypatch, ["c", "y"])
        outcome = RuleReview(tmp_path, console).review(rules)
        text = out.getvalue()
        assert "AR-01" in text
        assert ReviewInteraction.QUESTION.format(rule_id="AR-01") not in text
        assert ReviewInteraction.QUESTION.format(rule_id="AR-02") in text
        assert [rule.id for rule in outcome.accepted] == ["AR-01", "AR-02"]

    def test_a_conflict_is_resolved_before_the_summary_question(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rules = conflicting_rules()
        console, out = console_for(monkeypatch, ["c", "c", "r", "y"])
        outcome = RuleReview(tmp_path, console).review(rules)
        text = out.getvalue()
        view = ReviewView(console)
        conflict = view.conflict_line(rules[0], rules[1])
        assert conflict in text
        assert text.rindex(conflict) < text.index(RuleReview.QUESTION)
        assert outcome.cancelled is False
        assert [rule.id for rule in outcome.accepted] == ["AR-02"]

    def test_a_refused_summary_cancels_and_keeps_the_review_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        console, out = console_for(monkeypatch, ["c", "c", "n"])
        outcome = RuleReview(tmp_path, console).review([a_rule(1), a_rule(2)])
        assert outcome.cancelled is True
        assert outcome.accepted == []
        assert RuleReview.CANCELLED_LINE in out.getvalue()
        assert len(ReviewFile(tmp_path).read()) == 2

    def test_quitting_cancels_and_keeps_what_was_decided(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        console, out = console_for(monkeypatch, ["c", "q"])
        outcome = RuleReview(tmp_path, console).review([a_rule(1), a_rule(2)])
        assert outcome.cancelled is True
        assert outcome.accepted == []
        assert RuleReview.CANCELLED_LINE in out.getvalue()
        assert [decision.id for decision in ReviewFile(tmp_path).read()] == ["AR-01"]

    def test_no_rule_writes_the_empty_line_and_creates_no_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        console, out = console_for(monkeypatch, [])
        outcome = RuleReview(tmp_path, console).review([])
        assert outcome == ReviewOutcome()
        assert ReviewView.EMPTY_LINE in out.getvalue()
        assert not ReviewFile(tmp_path).path.exists()
