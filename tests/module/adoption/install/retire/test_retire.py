from __future__ import annotations

import io
from typing import ClassVar, List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.rule.enums import ExtractedRuleOrigin, ExtractedRuleStatus
from hscaffold.model.module.adoption.rule.rule import ExtractedRule
from hscaffold.model.module.adoption.rule.source.enums import RuleSourceKind
from hscaffold.model.module.adoption.rule.source.source import RuleSource
from hscaffold.module.adoption.install.retire.retire import RuleFileRetirement


class TestRuleFileRetirement:
    STYLE: ClassVar[str] = ".claude/rules/style.md"
    TESTS: ClassVar[str] = ".claude/rules/tests.md"

    def _rule(self, number: int, status: ExtractedRuleStatus, *paths: str) -> ExtractedRule:
        sources = [
            RuleSource(kind=RuleSourceKind.AI_INSTRUCTION, path=path, line_start=number, read_by="claude")
            for path in paths
        ]
        return ExtractedRule(
            id=f"AR-0{number}",
            statement=f"Rule number {number}.",
            origin=ExtractedRuleOrigin.INSTRUCTION,
            status=status,
            sources=sources,
        )

    def _retirement(
        self, monkeypatch: pytest.MonkeyPatch, typed: str, terminal: bool = True
    ) -> Tuple[RuleFileRetirement, io.StringIO, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO(typed)
        monkeypatch.setattr(keys, "isatty", lambda: terminal)
        probe = ModeProbe(environment={}, stdout=out, stdin=keys)
        return RuleFileRetirement(TerminalConsole(probe)), out, keys

    def _candidates(self, monkeypatch: pytest.MonkeyPatch, team: List[str], rules: List[ExtractedRule]) -> List[str]:
        retirement, _, _ = self._retirement(monkeypatch, "")
        return retirement.candidates(team, rules)

    def test_the_question_names_the_file_and_the_backup(self) -> None:
        assert RuleFileRetirement.QUESTION == (
            "Remove {path}? Every rule of it is now a harness rule, and a backup is saved first."
        )

    @pytest.mark.parametrize("status", [ExtractedRuleStatus.CONFIRMED, ExtractedRuleStatus.EDITED])
    def test_a_team_file_whose_rules_were_all_kept_is_a_candidate(
        self, monkeypatch: pytest.MonkeyPatch, status: ExtractedRuleStatus
    ) -> None:
        rules = [self._rule(1, status, self.STYLE), self._rule(2, ExtractedRuleStatus.CONFIRMED, self.STYLE)]
        assert self._candidates(monkeypatch, [self.STYLE], rules) == [self.STYLE]

    @pytest.mark.parametrize(
        "status", [ExtractedRuleStatus.REJECTED, ExtractedRuleStatus.EXTRACTED, ExtractedRuleStatus.PROPOSED]
    )
    def test_a_file_with_one_rule_not_kept_is_no_candidate(
        self, monkeypatch: pytest.MonkeyPatch, status: ExtractedRuleStatus
    ) -> None:
        rules = [self._rule(1, ExtractedRuleStatus.CONFIRMED, self.STYLE), self._rule(2, status, self.STYLE)]
        assert self._candidates(monkeypatch, [self.STYLE], rules) == []

    def test_every_source_of_a_rule_counts(self, monkeypatch: pytest.MonkeyPatch) -> None:
        rules = [self._rule(1, ExtractedRuleStatus.REJECTED, "CLAUDE.md", self.STYLE)]
        assert self._candidates(monkeypatch, [self.STYLE], rules) == []

    def test_a_team_file_no_rule_comes_from_is_no_candidate(self, monkeypatch: pytest.MonkeyPatch) -> None:
        rules = [self._rule(1, ExtractedRuleStatus.CONFIRMED, "CLAUDE.md")]
        assert self._candidates(monkeypatch, [self.STYLE], rules) == []

    def test_the_candidates_are_team_paths_only_and_sorted(self, monkeypatch: pytest.MonkeyPatch) -> None:
        rules = [self._rule(1, ExtractedRuleStatus.CONFIRMED, self.TESTS, "CLAUDE.md", self.STYLE)]
        assert self._candidates(monkeypatch, [self.TESTS, self.STYLE], rules) == [self.STYLE, self.TESTS]

    @pytest.mark.parametrize("typed", ["\n", "n\n"])
    def test_keep_is_the_answer_offered_first(self, monkeypatch: pytest.MonkeyPatch, typed: str) -> None:
        retirement, out, _ = self._retirement(monkeypatch, typed)
        assert retirement.ask([self.STYLE], False) == []
        assert f"{RuleFileRetirement.QUESTION.format(path=self.STYLE)} [y/N]" in out.getvalue()

    def test_a_yes_removes_that_file_only(self, monkeypatch: pytest.MonkeyPatch) -> None:
        retirement, out, _ = self._retirement(monkeypatch, "y\nn\n")
        assert retirement.ask([self.STYLE, self.TESTS], False) == [self.STYLE]
        assert RuleFileRetirement.QUESTION.format(path=self.TESTS) in out.getvalue()

    def test_the_yes_option_keeps_every_file_and_reads_nothing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        retirement, _, keys = self._retirement(monkeypatch, "y\ny\n")
        assert retirement.ask([self.STYLE, self.TESTS], True) == []
        assert keys.tell() == 0

    def test_no_terminal_keeps_every_file(self, monkeypatch: pytest.MonkeyPatch) -> None:
        retirement, _, keys = self._retirement(monkeypatch, "y\ny\n", terminal=False)
        assert retirement.ask([self.STYLE, self.TESTS], False) == []
        assert keys.tell() == 0

    def test_no_candidate_asks_nothing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        retirement, out, _ = self._retirement(monkeypatch, "")
        assert retirement.ask([], False) == []
        assert out.getvalue() == ""
