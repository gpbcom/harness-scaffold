from __future__ import annotations

# Standard library imports
import io
import logging
from typing import Callable, List, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.managed.generation.scan.review import ScanReview
from hscaffold.engine.managed.generation.scan.scan import SafetyScan
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanAnswer

Batch = List[Tuple[ManagedFile, bytes]]
Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]


def a_file(path: str, kind: ManagedFileKind, text: str) -> Tuple[ManagedFile, bytes]:
    managed = ManagedFile(path=path, tool="claude-code", kind=kind, template="template")
    return managed, text.encode("utf-8")


class TestScanReview:
    CURL = ".claude/skills/fetch/SKILL.md"
    TOKEN = ".claude/skills/token/SKILL.md"
    CLEAN = ".claude/skills/clean/SKILL.md"
    RULE = ".claude/rules/net.md"

    @pytest.fixture
    def terminal(self, monkeypatch: pytest.MonkeyPatch) -> Terminal:
        def build(lines: List[str], interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
            out = io.StringIO()
            keys = io.StringIO("".join(line + "\n" for line in lines))
            monkeypatch.setattr(out, "isatty", lambda: True)
            monkeypatch.setattr(keys, "isatty", lambda: True)
            environment = {"TERM": "xterm-256color", "COLUMNS": "120", "NO_COLOR": "1"}
            probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
            return TerminalConsole(probe), out

        return build

    def batch(self) -> Batch:
        return [
            a_file(self.CURL, ManagedFileKind.SKILL, "Fetch\ncurl https://host\n"),
            a_file(self.CLEAN, ManagedFileKind.SKILL, "Just plain prose here.\n"),
            a_file(self.TOKEN, ManagedFileKind.SKILL, "Use $GITHUB_TOKEN\n"),
            a_file(self.RULE, ManagedFileKind.RULE, "curl https://host\n"),
        ]

    def review(self, console: TerminalConsole) -> ScanReview:
        return ScanReview(console=console, scan=SafetyScan())

    def test_questions_gives_one_question_per_finding_with_the_recommended_option_first(
        self, terminal: Terminal
    ) -> None:
        console, _ = terminal([])
        questions = self.review(console).questions(self.batch())
        assert [question.finding.path for question in questions] == [self.CURL, self.TOKEN]
        for question in questions:
            assert question.options == [SafetyScanAnswer.SKIP, SafetyScanAnswer.WRITE, SafetyScanAnswer.OTHER]
            assert question.recommended == SafetyScanAnswer.SKIP

    def test_a_batch_with_no_finding_is_returned_equal_and_nothing_is_printed(self, terminal: Terminal) -> None:
        console, out = terminal([])
        files = [a_file(self.CLEAN, ManagedFileKind.SKILL, "Just plain prose here.\n")]
        assert self.review(console).review(files) == files
        assert out.getvalue() == ""

    def test_no_terminal_returns_the_batch_unchanged_with_one_warning_per_finding(self, terminal: Terminal) -> None:
        console, out = terminal(["skip"], interactive=False)
        files = self.batch()
        assert self.review(console).review(files) == files
        shown = out.getvalue()
        assert f"{self.CURL}:2" in shown
        assert f"{self.TOKEN}:1" in shown
        assert shown.count("(recommended)") == 2
        assert console.probe.stdin is not None
        assert console.probe.stdin.readline() == "skip\n"

    def test_skip_then_yes_leaves_the_skipped_file_out_and_keeps_the_others_in_order(self, terminal: Terminal) -> None:
        console, out = terminal(["skip", "write", "yes"])
        files = self.batch()
        kept = self.review(console).review(files)
        assert kept == [files[1], files[2], files[3]]
        assert f"Left out of this write: {self.CURL}." in out.getvalue()

    def test_skip_then_no_keeps_every_file(self, terminal: Terminal) -> None:
        console, out = terminal(["skip", "write", "no"])
        files = self.batch()
        assert self.review(console).review(files) == files
        assert "Nothing left out" in out.getvalue()

    def test_write_for_every_question_keeps_every_file_and_asks_no_confirmation(self, terminal: Terminal) -> None:
        console, out = terminal(["write", "write"])
        files = self.batch()
        assert self.review(console).review(files) == files
        assert "Leave these files out of the write?" not in out.getvalue()

    def test_other_then_a_typed_text_keeps_the_file_and_logs_nothing_of_the_text(
        self, terminal: Terminal, caplog: pytest.LogCaptureFixture
    ) -> None:
        console, out = terminal(["other", "my-private-words-42", "write"])
        files = self.batch()
        with caplog.at_level(logging.DEBUG):
            kept = self.review(console).review(files)
        assert kept == files
        assert f"{self.CURL} is written as it is" in out.getvalue()
        assert "my-private-words-42" not in caplog.text

    def test_two_findings_in_one_file_ask_one_question_once_it_is_skipped(self, terminal: Terminal) -> None:
        console, out = terminal(["skip", "yes"])
        files = [a_file(self.CURL, ManagedFileKind.SKILL, "curl https://host\nUse $GITHUB_TOKEN\n")]
        assert self.review(console).review(files) == []
        assert out.getvalue().count("Clarification (scan)") == 1

    def test_input_ending_before_an_answer_is_refused(self, terminal: Terminal) -> None:
        console, _ = terminal([])
        with pytest.raises(SETerminalNonInteractiveError):
            self.review(console).review(self.batch())

    def test_the_question_is_displayed_before_the_prompt(self, terminal: Terminal) -> None:
        console, out = terminal(["write", "write"])
        self.review(console).review(self.batch())
        shown = out.getvalue()
        assert f"Clarification (scan) in {self.CURL}, line 2" in shown
        assert "1. (Recommended) Leave the file out of this write" in shown
        assert shown.index("Clarification (scan)") < shown.index("Your answer")
