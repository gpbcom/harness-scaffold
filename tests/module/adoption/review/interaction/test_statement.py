from __future__ import annotations

import io
from typing import Dict, List, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.review.decision.decision import ReviewDecision
from hscaffold.module.adoption.review.interaction.statement import StatementPrompt


class TestStatementPrompt:
    def _console(self, monkeypatch: pytest.MonkeyPatch, lines: List[str]) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO("".join(line + "\n" for line in lines))
        monkeypatch.setattr(out, "isatty", lambda: True)
        monkeypatch.setattr(keys, "isatty", lambda: True)
        environment: Dict[str, str] = {"TERM": "xterm-256color", "COLUMNS": "120"}
        return TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys)), out

    def test_a_valid_statement_is_returned_stripped(self, monkeypatch: pytest.MonkeyPatch) -> None:
        console, _ = self._console(monkeypatch, ["  Every class has a docstring.  "])
        assert StatementPrompt(console, "AR-01").ask() == "Every class has a docstring."

    def test_the_question_names_the_rule(self, monkeypatch: pytest.MonkeyPatch) -> None:
        console, out = self._console(monkeypatch, ["Every class has a docstring."])
        StatementPrompt(console, "AR-07").ask()
        assert StatementPrompt.QUESTION.format(rule_id="AR-07") in out.getvalue()

    @pytest.mark.parametrize(
        ("refused", "line"),
        [
            ("", StatementPrompt.EMPTY_LINE),
            ("x" * (ReviewDecision.EDITED_STATEMENT_LENGTH_MAX + 1), StatementPrompt.TOO_LONG_LINE),
            ("Use the token ghp_abcdef for pushes.", StatementPrompt.SECRET_LINE),
        ],
    )
    def test_a_refused_statement_is_explained_and_asked_again(
        self, monkeypatch: pytest.MonkeyPatch, refused: str, line: str
    ) -> None:
        console, out = self._console(monkeypatch, [refused, "A valid statement."])
        assert StatementPrompt(console, "AR-01").ask() == "A valid statement."
        assert line in out.getvalue()

    def test_a_statement_of_the_maximum_length_is_taken(self, monkeypatch: pytest.MonkeyPatch) -> None:
        text = "x" * ReviewDecision.EDITED_STATEMENT_LENGTH_MAX
        console, out = self._console(monkeypatch, [text])
        assert StatementPrompt(console, "AR-01").ask() == text
        assert StatementPrompt.TOO_LONG_LINE not in out.getvalue()
