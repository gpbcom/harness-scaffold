from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleStatus
from hscaffold.module.adoption.review.exception import SEReviewFileError
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.adoption.review.interaction.interaction import ReviewInteraction
from hscaffold.module.adoption.review.review import RuleReview
from hscaffold.module.adoption.review.view.view import ReviewView
from tests.module.adoption.review.review.helpers import (
    a_decision,
    conflicting_rules,
    console_for,
    save_decisions,
    snapshot,
    three_rules,
)


class TestUnattendedReview:
    def test_undecided_rules_wait_and_nothing_is_asked_or_written(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rules = three_rules()
        path = save_decisions(
            tmp_path,
            [a_decision(rules[0], DecisionStatus.CONFIRMED), a_decision(rules[1], DecisionStatus.CONFIRMED)],
        )
        before = path.read_text(encoding="utf-8")
        console, out = console_for(monkeypatch, [], interactive=False)
        outcome = RuleReview(tmp_path, console).review(rules)
        assert outcome.cancelled is False
        assert [rule.id for rule in outcome.accepted] == ["AR-01", "AR-02"]
        assert outcome.waiting_items == 1
        undecided = next(rule for rule in outcome.rules if rule.id == "AR-03")
        assert undecided.status == ExtractedRuleStatus.EXTRACTED
        assert "1 waiting for review" in out.getvalue()
        assert ReviewInteraction.QUESTION.format(rule_id="AR-03") not in out.getvalue()
        assert RuleReview.QUESTION not in out.getvalue()
        assert path.read_text(encoding="utf-8") == before

    def test_with_no_review_file_none_is_created(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        console, out = console_for(monkeypatch, [], interactive=False)
        outcome = RuleReview(tmp_path, console).review(three_rules())
        assert outcome.accepted == []
        assert outcome.waiting_items == 3
        assert "3 waiting for review" in out.getvalue()
        assert not ReviewFile(tmp_path).path.exists()

    def test_an_unresolved_conflict_is_a_warning_and_keeps_both_rules_out(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        rules = conflicting_rules()
        save_decisions(
            tmp_path,
            [a_decision(rules[0], DecisionStatus.CONFIRMED), a_decision(rules[1], DecisionStatus.CONFIRMED)],
        )
        console, out = console_for(monkeypatch, [], interactive=False)
        outcome = RuleReview(tmp_path, console).review(rules)
        assert ReviewView(console).conflict_line(rules[0], rules[1]) in out.getvalue()
        assert outcome.accepted == []
        assert outcome.waiting_items == 2

    def test_an_invalid_review_file_raises_and_is_left_untouched(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        path = ReviewFile(tmp_path).path
        path.parent.mkdir(parents=True)
        path.write_text("decisions:\n  - id: AR-01\n    status: maybe\n", encoding="utf-8")
        before = snapshot(tmp_path)
        console, out = console_for(monkeypatch, ["c", "y"])
        with pytest.raises(SEReviewFileError):
            RuleReview(tmp_path, console).review(three_rules())
        assert ReviewInteraction.QUESTION.format(rule_id="AR-01") not in out.getvalue()
        assert RuleReview.QUESTION not in out.getvalue()
        assert snapshot(tmp_path) == before
