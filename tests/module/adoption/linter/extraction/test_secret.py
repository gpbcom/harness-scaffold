from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.linter.outcome.outcome import LinterOutcome
from hscaffold.model.module.adoption.scan.language.language import LanguageFinding
from hscaffold.module.adoption.linter.extraction.extraction import LinterExtraction
from hscaffold.module.adoption.linter.view.view import LinterView
from tests.module.adoption.linter.extraction.stand_in_pack import StandInPack
from tests.module.lifecycle.tty import TtyProbe

TOKEN = "ghp_abcdefghijklmnopqrstuvwxyz0123456789"


def a_finding(*files: str) -> LanguageFinding:
    return LanguageFinding(id="newtool", name="Newtool", folders=["."], config_files=list(files))


def shown(outcome: LinterOutcome) -> str:
    probe = TtyProbe()
    LinterView(TerminalConsole(probe=probe)).display(outcome)
    return probe.output.getvalue()


class TestSecret:
    def test_a_token_in_a_statement_is_in_no_rule_report_or_log(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "newtool.toml").write_text(f"api-token = {TOKEN}\n", encoding="utf-8")
        with caplog.at_level("DEBUG"):
            outcome = LinterExtraction(tmp_path).extract([(a_finding("newtool.toml"), StandInPack())])
        assert len(outcome.rules) == 1
        assert TOKEN not in outcome.model_dump_json()
        assert TOKEN not in shown(outcome)
        assert TOKEN not in caplog.text

    def test_a_token_in_the_cause_of_an_error_is_in_no_unread_file_report_or_log(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        (tmp_path / "newtool.toml").write_text("anything\n", encoding="utf-8")
        pack = StandInPack(unreadable=[("newtool.toml", f"unexpected {TOKEN}")])
        with caplog.at_level("DEBUG"):
            outcome = LinterExtraction(tmp_path).extract([(a_finding("newtool.toml"), pack)])
        assert len(outcome.unread) == 1
        assert outcome.unread[0].message == LinterExtraction.HIDDEN_MESSAGE.format(path="newtool.toml")
        assert TOKEN not in outcome.model_dump_json()
        assert TOKEN not in shown(outcome)
        assert TOKEN not in caplog.text
