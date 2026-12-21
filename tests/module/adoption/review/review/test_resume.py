from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.adoption.review.interaction.interaction import ReviewInteraction
from hscaffold.module.adoption.review.review import RuleReview
from tests.module.adoption.review.review.helpers import a_decision, a_rule, console_for, save_decisions


class TestResumedReview:
    def test_a_cancelled_review_resumes_with_the_decisions_it_kept(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rules = [a_rule(1), a_rule(2)]
        first, _ = console_for(monkeypatch, ["c", "q"])
        assert RuleReview(tmp_path, first).review(rules).cancelled is True
        second, out = console_for(monkeypatch, ["c", "y"])
        outcome = RuleReview(tmp_path, second).review(rules)
        assert outcome.cancelled is False
        assert [rule.id for rule in outcome.accepted] == ["AR-01", "AR-02"]
        assert ReviewInteraction.QUESTION.format(rule_id="AR-01") not in out.getvalue()
        assert ReviewInteraction.QUESTION.format(rule_id="AR-02") in out.getvalue()

    def test_a_decision_on_a_changed_statement_is_asked_again(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        old = a_rule(1, statement="The old statement.")
        save_decisions(tmp_path, [a_decision(old, DecisionStatus.CONFIRMED)])
        console, out = console_for(monkeypatch, ["r", "y"])
        outcome = RuleReview(tmp_path, console).review([a_rule(1, statement="The new statement.")])
        assert ReviewInteraction.QUESTION.format(rule_id="AR-01") in out.getvalue()
        assert outcome.accepted == []

    def test_a_fully_decided_file_goes_straight_to_the_summary_question(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rules = [a_rule(1)]
        save_decisions(tmp_path, [a_decision(rules[0], DecisionStatus.REJECTED)])
        before = ReviewFile(tmp_path).path.read_text(encoding="utf-8")
        console, out = console_for(monkeypatch, ["y"])
        outcome = RuleReview(tmp_path, console).review(rules)
        assert RuleReview.QUESTION in out.getvalue()
        assert outcome.accepted == []
        assert outcome.cancelled is False
        assert ReviewFile(tmp_path).path.read_text(encoding="utf-8") == before
