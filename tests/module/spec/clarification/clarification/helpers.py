from __future__ import annotations

# Standard library imports
import io
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.clarification.edit.edit import ClarificationEdit
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.spec.clarification.clarification import SpecClarification
from hscaffold.module.spec.tree.tree import SpecTree
from tests.module.spec.clarification.clarification.stand_in_check import StandInCheck


class ClarificationProject:
    """A project in a folder, with one page of four lines, a real tree, and a real console over in-memory streams.

    The findings it builds have two options, the first with an edit of the line and the second with none, so that the
    raised question has a free option as its third.

    Attributes:
        PAGE (str): The page, below the specifications folder.
        LINES (List[str]): The lines of the page.
        AFTER (str): The text the edit of the first finding gives to its line.
        root (Path): The project root.
        specs (Path): The specifications folder.
        tree (SpecTree): The tree with the page added.
        out (io.StringIO): What the console writes.
        keys (io.StringIO): What the console reads.
        console (TerminalConsole): The console, plain and 120 columns wide.
        config (HarnessConfig): A valid configuration.
    """

    PAGE = "a.md"
    LINES = ["# Board", "", "The board should update quickly.", "It lists the cards."]
    AFTER = "The board SHALL update within 5 seconds."
    CONFIG = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }

    def __init__(
        self,
        monkeypatch: pytest.MonkeyPatch,
        root: Path,
        answers: str = "",
        interactive: bool = True,
        out_tty: bool = True,
        lines: Optional[List[str]] = None,
    ) -> None:
        self.monkeypatch = monkeypatch
        self.root = root
        self.specs = root / "docs" / "specs"
        self.lines = list(lines) if lines is not None else list(self.LINES)
        self.page = self.specs / self.PAGE
        self.page.parent.mkdir(parents=True, exist_ok=True)
        self.page.write_text("\n".join(self.lines) + "\n", encoding="utf-8")
        self.tree = SpecTree(self.specs)
        self.tree.add(self.page)
        self.out = io.StringIO()
        self.keys = io.StringIO(answers)
        monkeypatch.setattr(self.out, "isatty", lambda: out_tty)
        monkeypatch.setattr(self.keys, "isatty", lambda: interactive)
        probe = ModeProbe(
            environment={"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"},
            stdout=self.out,
            stdin=self.keys,
        )
        self.console = TerminalConsole(probe)
        self.config = HarnessConfig.model_validate(self.CONFIG)

    ############################
    # Publicly Exposed Methods #
    ############################

    def interrupt_after(self, reads: int) -> None:
        """Make the input raise ``KeyboardInterrupt`` at the read that follows the given number of reads.

        Args:
            reads (int): How many reads answer normally first.
        """
        original = self.keys.readline
        done: List[int] = []

        def readline(size: int = -1) -> str:
            if len(done) >= reads:
                raise KeyboardInterrupt
            done.append(1)
            return original(size)

        self.monkeypatch.setattr(self.keys, "readline", readline)

    def edit(self, line: int = 3, after: str = AFTER, before: Optional[str] = None) -> ClarificationEdit:
        """Build an edit of a line of the page.

        Args:
            line (int): The line, from 1.
            after (str): The new text of the line.
            before (Optional[str]): The text it expects, the line of the page by default.

        Returns:
            ClarificationEdit: The edit.
        """
        return ClarificationEdit(
            page=self.PAGE,
            line=line,
            before=before if before is not None else self.lines[line - 1],
            after=after,
        )

    def finding(
        self,
        line: int = 3,
        check: ClarificationCheck = ClarificationCheck.WORDING,
        text: str = "The word quickly is vague.",
        after: str = AFTER,
        before: Optional[str] = None,
    ) -> ClarificationFinding:
        """Build a finding of the page with two options, the first with an edit.

        Args:
            line (int): The line, from 1.
            check (ClarificationCheck): The check that found it.
            text (str): What looks fishy.
            after (str): The new text of the line in the first option.
            before (Optional[str]): The text the edit expects, the line of the page by default.

        Returns:
            ClarificationFinding: The finding.
        """
        options = [
            ClarificationOption(
                label="Within 5 seconds",
                reason="the other timings are in seconds",
                edit=self.edit(line, after, before),
            ),
            ClarificationOption(label="Keep it and record why"),
        ]
        return ClarificationFinding(check=check, page=self.PAGE, line=line, finding=text, options=options)

    def second(self) -> ClarificationFinding:
        """Build a finding of the last line of the page.

        Returns:
            ClarificationFinding: The finding.
        """
        return self.finding(line=4, text="The cards are not defined.", after="It lists the cards and the lanes.")

    def check(self, *findings: ClarificationFinding) -> StandInCheck:
        """Build a check that finds the given findings.

        Args:
            *findings (ClarificationFinding): What it finds.

        Returns:
            StandInCheck: The check.
        """
        return StandInCheck(lambda: list(findings))

    def crashing(self) -> StandInCheck:
        """Build a check that crashes.

        Returns:
            StandInCheck: The check.
        """

        def crash() -> List[ClarificationFinding]:
            raise RuntimeError("The check is broken.")

        return StandInCheck(crash)

    def one_option(self) -> StandInCheck:
        """Build a check that builds a question with one option, which the model refuses.

        Returns:
            StandInCheck: The check.
        """

        def build() -> List[ClarificationFinding]:
            return [
                ClarificationFinding(
                    check=ClarificationCheck.WORDING,
                    page=self.PAGE,
                    line=3,
                    finding="One option.",
                    options=[ClarificationOption(label="Only this")],
                )
            ]

        return StandInCheck(build)

    def clarification(self) -> SpecClarification:
        """Build the flow over the project.

        Returns:
            SpecClarification: The flow.
        """
        return SpecClarification(self.root, self.tree, self.console)

    def raised(
        self, *findings: ClarificationFinding, asking: bool = True
    ) -> Tuple[SpecClarification, List[ClarificationQuestion]]:
        """Raise the findings.

        Args:
            *findings (ClarificationFinding): What the check finds.
            asking (bool): Whether the questions may be asked.

        Returns:
            Tuple[SpecClarification, List[ClarificationQuestion]]: The flow and the questions it raised.
        """
        flow = self.clarification()
        return flow, flow.raise_all([self.check(*findings)], self.config, asking=asking)

    def asked(self, *findings: ClarificationFinding) -> List[ClarificationQuestion]:
        """Raise the findings and settle them, with a result of success.

        Args:
            *findings (ClarificationFinding): What the check finds.

        Returns:
            List[ClarificationQuestion]: The questions in their last state.
        """
        flow, questions = self.raised(*findings)
        return flow.settle(questions, 0, ExitCode.SUCCESS)

    def page_lines(self) -> List[str]:
        """Read the lines of the page from the disk.

        Returns:
            List[str]: The lines.
        """
        return self.page.read_text(encoding="utf-8").split("\n")[:-1]

    def files(self) -> Dict[str, str]:
        """Read every file of the project.

        Returns:
            Dict[str, str]: The text of each file by relative path.
        """
        return {
            path.relative_to(self.root).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }
