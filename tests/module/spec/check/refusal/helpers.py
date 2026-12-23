from __future__ import annotations

# Standard library imports
import io
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence, Tuple, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.clarification.record.record import ClarificationRecord
from tests.module.spec.check.helpers import CheckProject


class RefusalProject(CheckProject):
    """A structurally clean project that the usage check, the duplicate check or the contradiction check asks about.

    No AI tool is set up, so no agent is ever called. ``persona`` adds a persona that nothing cites, ``pair`` adds two
    entities named "Customer" and "Customers" cited by the first business rule, and ``contradiction`` makes the two
    business rules state different delays for the same IDs.
    """

    CONFIG_TEXT = CheckProject.CONFIG_TEXT.replace("ai-tools:\n- id: claude-code\n  scope: project\n", "ai-tools: []\n")
    DATA = f"{CheckProject.FEATURE}/data"
    UNCITED = "01-users/personas/u02-second-persona.md"
    CUSTOMER = f"{DATA}/e-f4-01-customer.md"
    CUSTOMERS = f"{DATA}/e-f4-02-customers.md"
    USAGE_FINDING: ClassVar[str] = "U02 Second persona is cited by no use case and no business rule."
    DUPLICATE_FINDING: ClassVar[str] = (
        f"Possible duplicate entity: E-F4-01 Customer ({CUSTOMER}) and E-F4-02 Customers ({CUSTOMERS})"
        " have the same name."
    )
    ASKED_AGAIN: ClassVar[str] = "Not answered: run hscaffold spec check in a terminal to answer it."

    def __init__(self, tmp_path: Path, persona: bool = False, pair: bool = False, contradiction: bool = False) -> None:
        super().__init__(tmp_path, populate=False)
        extras: Dict[str, str] = {self.USE_CASE: "U01 does it."}
        if persona:
            self.items.append((self.UNCITED, "persona", "🧑", "U02", "Second persona"))
        if pair:
            self.FOLDERS = {**CheckProject.FOLDERS, self.DATA: ("🗃️", "Data")}
            self.items.append((self.CUSTOMER, "entity", "🗃️", "E-F4-01", "Customer"))
            self.items.append((self.CUSTOMERS, "entity", "🗃️", "E-F4-02", "Customers"))
            extras[self.RULE_ONE] = "E-F4-01 and E-F4-02 are kept."
        if contradiction:
            extras[self.RULE_ONE] = "U01 and D1 get an answer within 5 seconds."
            extras[self.RULE_TWO] = "U01 and D1 get an answer within 10 seconds."
        self._write_tree()
        for item in self.items:
            if item[0] in extras:
                self.write(item[0], self._page(item, extras[item[0]]))

    ############################
    # Publicly Exposed Methods #
    ############################

    def session(
        self,
        monkeypatch: pytest.MonkeyPatch,
        answers: str = "",
        interactive: bool = True,
        report_format: SpecReportFormat = SpecReportFormat.TEXT,
        checks: Optional[Sequence[SemanticCheck]] = None,
    ) -> Tuple[ExitCode, str, io.StringIO]:
        """Run the check, with its default checks, and return its code, its output and the input stream."""
        out = io.StringIO()
        keys = io.StringIO(answers)
        monkeypatch.setattr(out, "isatty", lambda: interactive)
        monkeypatch.setattr(keys, "isatty", lambda: interactive)
        environment = {"NO_COLOR": "1", "COLUMNS": "400", "TERM": "dumb"}
        console = TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys))
        flow = SpecCheck(self.roots(), console=console, report_format=report_format, checks=checks)
        return flow.check(), out.getvalue(), keys

    def failures(self, output: str) -> List[str]:
        """Return the failure and result lines of an output."""
        return [line for line in output.splitlines() if line.startswith(("FAIL  ", "Result   "))]

    def refusal(self, page: str, check: str, finding: str) -> str:
        """Return the failure line expected for an unanswered finding on the title of a page."""
        return f"FAIL  {page}  line {self.line_of(page, '# ')}  {check}  {finding} {self.ASKED_AGAIN}"

    def result(self, count: int) -> str:
        """Return the last line expected after the failure lines."""
        return f"Result   FAIL: {count} unanswered findings. Exit code 1."

    def record(self, monkeypatch: pytest.MonkeyPatch, answers: Dict[str, Union[int, ClarificationAnswer]]) -> None:
        """Write the record of an earlier run that gave each question of the named checks its answer."""
        _, raw, _ = self.session(monkeypatch, interactive=False, report_format=SpecReportFormat.JSON)
        questions = [ClarificationQuestion.model_validate(item) for item in json.loads(raw)["questions"]]
        assert set(answers) <= {question.check.value for question in questions}
        now = datetime.now(UTC)
        answered = [
            question.answered(answers[question.check.value], now) if question.check.value in answers else question
            for question in questions
        ]
        ClarificationRecord(self.root, run="earlier").write(answered)

    def pages(self) -> Dict[str, str]:
        """Return the text of every page of the specifications folder."""
        return {
            path.relative_to(self.docs).as_posix(): path.read_text(encoding="utf-8")
            for path in sorted(self.docs.rglob("*.md"))
        }
