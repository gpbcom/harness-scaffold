from __future__ import annotations

import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.review.decision.enums import DecisionStatus
from hscaffold.model.module.adoption.review.enums import ReviewAction
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.review.file.file import ReviewFile
from hscaffold.module.adoption.review.interaction.interaction import ReviewInteraction
from hscaffold.module.adoption.review.interaction.statement import StatementPrompt
from hscaffold.module.adoption.review.ledger.ledger import ReviewLedger
from hscaffold.module.adoption.review.view.view import ReviewView


class TestReviewInteraction:
    def _console(self, monkeypatch: pytest.MonkeyPatch, lines: List[str]) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment: Dict[str, str] = {"TERM": "xterm-256color", "COLUMNS": "120"}
        return TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys)), out

    def _rule(
        self,
        number: int,
        origin: ExtractedRuleOrigin = ExtractedRuleOrigin.INSTRUCTION,
        conflicts: Optional[List[str]] = None,
    ) -> ExtractedRule:
        return ExtractedRule(
            id=f"AR-{number:02d}",
            statement=f"Rule number {number} holds.",
            origin=origin,
            sources=[RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=f"doc{number}.md", read_by="claude")],
            conflicts_with=conflicts or [],
        )

    def _setup(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, lines: List[str]
    ) -> Tuple[ReviewInteraction, ReviewLedger, ReviewFile, ReviewView, io.StringIO]:
        console, out = self._console(monkeypatch, lines)
        view = ReviewView(console)
        ledger = ReviewLedger()
        file = ReviewFile(tmp_path)
        return ReviewInteraction(console, view, ledger, file), ledger, file, view, out

    def _status(self, file: ReviewFile, rule: ExtractedRule) -> ExtractedRuleStatus:
        return ReviewLedger(file.read()).apply(rule).status

    @pytest.mark.parametrize(
        ("key", "status"),
        [("c", ExtractedRuleStatus.CONFIRMED), ("r", ExtractedRuleStatus.REJECTED)],
    )
    def test_a_key_decides_one_rule_and_the_file_holds_it_at_once(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, key: str, status: ExtractedRuleStatus
    ) -> None:
        interaction, ledger, file, _, _ = self._setup(monkeypatch, tmp_path, [key, "s"])
        rules = [self._rule(1), self._rule(2)]
        assert interaction.ask(rules) == ReviewAction.SUMMARY
        assert self._status(file, rules[0]) == status
        assert file.read() == ledger.saved()
        assert not ledger.is_decided(rules[1])

    def test_the_file_holds_each_decision_before_the_next_question(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        interaction, _, file, _, _ = self._setup(monkeypatch, tmp_path, ["c"])
        rules = [self._rule(1), self._rule(2)]
        with pytest.raises(SETerminalNonInteractiveError):
            interaction.ask(rules)
        assert self._status(file, rules[0]) == ExtractedRuleStatus.CONFIRMED
        assert self._status(file, rules[1]) != ExtractedRuleStatus.CONFIRMED

    def test_an_edit_keeps_the_original_statement(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        interaction, ledger, file, _, _ = self._setup(monkeypatch, tmp_path, ["e", "A better statement.", "s"])
        rule = self._rule(1)
        interaction.ask([rule])
        edited = ReviewLedger(file.read()).apply(rule)
        assert edited.status == ExtractedRuleStatus.EDITED
        assert edited.statement == "A better statement."
        assert edited.original_statement == rule.statement
        assert file.read() == ledger.saved()

    def test_an_empty_edit_is_refused_then_a_valid_one_is_taken(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        interaction, _, file, _, out = self._setup(monkeypatch, tmp_path, ["e", "", "A better statement.", "s"])
        rule = self._rule(1)
        interaction.ask([rule])
        assert StatementPrompt.EMPTY_LINE in out.getvalue()
        assert ReviewLedger(file.read()).apply(rule).statement == "A better statement."

    def test_a_confirms_the_group_rules_with_no_conflict(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        interaction, ledger, file, view, _ = self._setup(monkeypatch, tmp_path, ["a", "r", "r", "s"])
        rules = [
            self._rule(1),
            self._rule(2),
            self._rule(3, conflicts=["AR-04"]),
            self._rule(4, conflicts=["AR-03"]),
            self._rule(5, origin=ExtractedRuleOrigin.LINTER),
        ]
        assert view.group_of(rules[0]) == view.group_of(rules[1])
        assert view.group_of(rules[0]) != view.group_of(rules[4])
        interaction.ask(rules)
        assert self._status(file, rules[0]) == ExtractedRuleStatus.CONFIRMED
        assert self._status(file, rules[1]) == ExtractedRuleStatus.CONFIRMED
        assert not ledger.is_decided(rules[4])
        assert file.read() == ledger.saved()

    def test_d_shows_the_details_and_asks_again_about_the_same_rule(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        interaction, _, file, _, out = self._setup(monkeypatch, tmp_path, ["d", "c", "s"])
        rule = self._rule(1)
        interaction.ask([rule])
        assert "doc1.md" in out.getvalue()
        assert out.getvalue().count(ReviewInteraction.QUESTION.format(rule_id="AR-01")) == 2
        assert self._status(file, rule) == ExtractedRuleStatus.CONFIRMED

    def test_n_leaves_the_rule_undecided(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        interaction, ledger, file, _, _ = self._setup(monkeypatch, tmp_path, ["n", "c"])
        rules = [self._rule(1), self._rule(2)]
        assert interaction.ask(rules) == ReviewAction.SUMMARY
        assert not ledger.is_decided(rules[0])
        assert ledger.is_decided(rules[1])
        assert self._status(file, rules[0]) not in (ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.REJECTED)

    def test_q_returns_quit_at_once(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        interaction, ledger, _, _, _ = self._setup(monkeypatch, tmp_path, ["c", "q"])
        rules = [self._rule(1), self._rule(2), self._rule(3)]
        assert interaction.ask(rules) == ReviewAction.QUIT
        assert ledger.is_decided(rules[0])
        assert not ledger.is_decided(rules[2])

    def test_s_ends_the_first_pass_and_returns_summary(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        interaction, ledger, _, _, _ = self._setup(monkeypatch, tmp_path, ["s"])
        rules = [self._rule(1)]
        assert interaction.ask(rules) == ReviewAction.SUMMARY
        assert not ledger.is_decided(rules[0])

    def test_a_decided_rule_is_never_asked_about(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        interaction, ledger, _, _, out = self._setup(monkeypatch, tmp_path, ["c"])
        rules = [self._rule(1), self._rule(2)]
        ledger.decide(rules[0], DecisionStatus.CONFIRMED)
        interaction.ask(rules)
        assert ReviewInteraction.QUESTION.format(rule_id="AR-01") not in out.getvalue()
        assert ReviewInteraction.QUESTION.format(rule_id="AR-02") in out.getvalue()

    def test_the_rules_are_asked_in_group_order_then_input_order(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        interaction, _, _, view, out = self._setup(monkeypatch, tmp_path, ["n", "n", "n"])
        rules = [
            self._rule(1, origin=ExtractedRuleOrigin.INFERRED),
            self._rule(2, origin=ExtractedRuleOrigin.LINTER),
            self._rule(3, origin=ExtractedRuleOrigin.INSTRUCTION),
        ]
        interaction.ask(rules)
        expected = sorted(rules, key=lambda rule: view.GROUP_ORDER.index(view.group_of(rule)))
        text = out.getvalue()
        positions = [text.index(ReviewInteraction.QUESTION.format(rule_id=rule.id)) for rule in expected]
        assert positions == sorted(positions)

    def test_an_unresolved_conflict_is_asked_about_until_one_is_rejected(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        interaction, ledger, file, view, out = self._setup(monkeypatch, tmp_path, ["c", "c", "c", "r"])
        rules = [self._rule(1, conflicts=["AR-02"]), self._rule(2, conflicts=["AR-01"])]
        assert interaction.ask(rules) == ReviewAction.SUMMARY
        assert ledger.unresolved_conflicts(rules) == []
        assert view.conflict_line("AR-01", "AR-02") in out.getvalue()
        assert self._status(file, rules[1]) == ExtractedRuleStatus.REJECTED

    def test_q_during_a_conflict_returns_quit(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        interaction, ledger, _, _, _ = self._setup(monkeypatch, tmp_path, ["c", "c", "q"])
        rules = [self._rule(1, conflicts=["AR-02"]), self._rule(2, conflicts=["AR-01"])]
        assert interaction.ask(rules) == ReviewAction.QUIT
        assert ledger.unresolved_conflicts(rules) != []

    def test_input_that_ends_raises_with_the_decisions_already_saved(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        interaction, _, file, _, _ = self._setup(monkeypatch, tmp_path, ["r"])
        rules = [self._rule(1), self._rule(2)]
        with pytest.raises(SETerminalNonInteractiveError):
            interaction.ask(rules)
        assert self._status(file, rules[0]) == ExtractedRuleStatus.REJECTED
