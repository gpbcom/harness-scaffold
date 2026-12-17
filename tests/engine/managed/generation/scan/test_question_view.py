from __future__ import annotations

# Standard library imports
import io
from typing import Callable, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.engine.managed.generation.scan.question_view import ScanQuestionView
from hscaffold.model.engine.managed.safety.scan.enums import SafetyScanAnswer, SafetyScanKind
from hscaffold.model.engine.managed.safety.scan.finding.finding import SafetyScanFinding
from hscaffold.model.engine.managed.safety.scan.question.question import SafetyScanQuestion

Terminal = Callable[..., Tuple[TerminalConsole, io.StringIO]]


class TestScanQuestionView:
    @pytest.fixture
    def terminal(self, monkeypatch: pytest.MonkeyPatch) -> Terminal:
        def build(interactive: bool = True) -> Tuple[TerminalConsole, io.StringIO]:
            out = io.StringIO()
            keys = io.StringIO("")
            monkeypatch.setattr(out, "isatty", lambda: True)
            monkeypatch.setattr(keys, "isatty", lambda: True)
            environment = {"TERM": "xterm-256color", "COLUMNS": "200", "NO_COLOR": "1"}
            probe = ModeProbe(environment=environment, stdout=out, stdin=keys, non_interactive=not interactive)
            return TerminalConsole(probe), out

        return build

    def question(self, options: Optional[List[SafetyScanAnswer]] = None) -> SafetyScanQuestion:
        finding = SafetyScanFinding(
            path="hooks/deploy.sh",
            line=7,
            kind=SafetyScanKind.NETWORK,
            check="curl",
            what="Reaches the network with curl",
        )
        if options is None:
            return SafetyScanQuestion(finding=finding)
        return SafetyScanQuestion(finding=finding, options=options)

    def test_a_question_names_the_file_and_the_line_then_the_options_in_order(self, terminal: Terminal) -> None:
        console, out = terminal()
        ScanQuestionView(console).display(self.question())
        text = out.getvalue()
        expected = [
            "Clarification (scan) in hooks/deploy.sh, line 7",
            "Reaches the network with curl.",
            "1. (Recommended) Leave the file out of this write",
            "2. Write it as it is",
            "3. Another answer (type it)",
        ]
        positions = [text.index(part) for part in expected]
        assert positions == sorted(positions)

    def test_the_recommended_option_is_the_first_one(self, terminal: Terminal) -> None:
        console, out = terminal()
        options = [SafetyScanAnswer.WRITE, SafetyScanAnswer.SKIP, SafetyScanAnswer.OTHER]
        ScanQuestionView(console).display(self.question(options))
        text = out.getvalue()
        assert "1. (Recommended) Write it as it is" in text
        assert "(Recommended) Leave the file out" not in text

    def test_a_question_prints_nothing_but_the_finding_fields_and_the_options(self, terminal: Terminal) -> None:
        console, out = terminal()
        ScanQuestionView(console).display(self.question())
        lines = [line.strip() for line in out.getvalue().splitlines() if line.strip()]
        assert lines == [
            "Clarification (scan) in hooks/deploy.sh, line 7",
            "Reaches the network with curl.",
            "1. (Recommended) Leave the file out of this write",
            "2. Write it as it is",
            "3. Another answer (type it)",
        ]

    def test_a_warning_is_one_line_in_plain_non_interactive_mode(self, terminal: Terminal) -> None:
        console, out = terminal(interactive=False)
        ScanQuestionView(console).warning(self.question())
        expected = (
            "clarification (scan) hooks/deploy.sh:7 Reaches the network with curl. "
            "Options: leave the file out (recommended), write it as it is, another answer."
        )
        lines = [line for line in out.getvalue().splitlines() if line.strip()]
        assert len(lines) == 1
        assert expected in lines[0]

    def test_a_warning_recommends_the_first_option(self, terminal: Terminal) -> None:
        console, out = terminal(interactive=False)
        options = [SafetyScanAnswer.WRITE, SafetyScanAnswer.SKIP, SafetyScanAnswer.OTHER]
        ScanQuestionView(console).warning(self.question(options))
        assert "Options: write it as it is (recommended), leave the file out, another answer." in out.getvalue()

    def test_a_view_with_no_console_builds_its_own(self) -> None:
        view = ScanQuestionView()
        assert isinstance(view.console, TerminalConsole)
