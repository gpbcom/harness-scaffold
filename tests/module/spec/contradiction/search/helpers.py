from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.check.semantic.semantic import SemanticCheck
from hscaffold.module.spec.contradiction.search.search import ContradictionSearch
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class ContradictionProject(CheckProject):
    """A project in ``tmp_path`` with no AI tool, whose pages pass every structural check.

    It adds two business rules that cite the same two IDs on one line each, one with 5 seconds and one with
    10 seconds, so the contradiction check finds one pair. It also builds the flows on a plain console that writes to
    memory, and generates the large corpus of the speed budget.
    """

    CONFIG_TEXT = "".join(
        [
            "project:\n  name: demo\nlanguages:\n- python\n",
            "git:\n  host: github\nproject-management:\n  tool: none\nai-tools: []\n",
        ]
    )
    SHARED = "BR-F4-01 and BR-F4-02"
    RULE_FIVE = "06-decisions/d2-five-seconds.md"
    RULE_TEN = "06-decisions/d3-ten-seconds.md"

    def __init__(self, tmp_path: Path, contradictions: bool = True) -> None:
        tmp_path.mkdir(parents=True, exist_ok=True)
        super().__init__(tmp_path)
        if contradictions:
            self.add_contradiction()

    ############################
    # Publicly Exposed Methods #
    ############################

    def add_contradiction(self) -> None:
        """Add two decisions that cite the same two IDs on one line each, with 5 seconds and with 10 seconds."""
        for relative, spec_id, name, seconds in (
            (self.RULE_FIVE, "D2", "Five seconds", 5),
            (self.RULE_TEN, "D3", "Ten seconds", 10),
        ):
            item = (relative, "decision", "📜", spec_id, name)
            self.items.append(item)
            self.write(relative, self._page(item, f"{self.SHARED} must answer within {seconds} seconds."))
        self.write("06-decisions/README.md", self._readme("06-decisions"))

    def break_a_link(self) -> None:
        """Add a link to a page that does not exist to the first rule."""
        self.replace(self.RULE_ONE, "Filled in.", "Filled in. See [nothing](missing-page.md).")

    def search(
        self, report_format: SpecReportFormat = SpecReportFormat.TEXT, folder: Optional[str] = None
    ) -> ContradictionSearch:
        """Return the search flow on the project, with a plain console that writes to ``self.probe``."""
        self.probe = TtyProbe(interactive=False)
        return ContradictionSearch(
            self.roots(), folder=folder, console=TerminalConsole(probe=self.probe), report_format=report_format
        )

    def run_search(
        self, report_format: SpecReportFormat = SpecReportFormat.TEXT, folder: Optional[str] = None
    ) -> Tuple[ExitCode, str]:
        """Run the search and return its exit code with what it printed."""
        code = self.search(report_format, folder).search()
        return code, self.probe.output.getvalue()

    def run_check(self, checks: Optional[List[SemanticCheck]] = None) -> Tuple[ExitCode, str]:
        """Run ``SpecCheck`` with the given checks (the default ones when ``None``) and return code and output."""
        self.probe = TtyProbe(interactive=False)
        flow = SpecCheck(self.roots(), console=TerminalConsole(probe=self.probe), checks=checks)
        code = flow.check()
        return code, self.probe.output.getvalue()

    def generate(self, page_count: int, group_size: int) -> Path:
        """Write ``page_count`` pages, in groups of ``group_size`` that share two IDs and differ in their number.

        Args:
            page_count (int): The number of pages to write.
            group_size (int): The number of pages that cite the same two IDs, the first two of the group.

        Returns:
            Path: The folder of the pages.
        """
        folder = self.root / "generated" / "02-functional" / "f09-generated" / "business-rules"
        folder.mkdir(parents=True)
        for number in range(page_count):
            group = number // group_size
            first, second = group * group_size, group * group_size + 1
            shared = f"BR-F9-{first:03d} and BR-F9-{second:03d}"
            seconds = number % group_size + 1
            text = f"# BR-F9-{number:03d} Page {number}\n\n{shared} must answer within {seconds} seconds.\n"
            (folder / f"br-f9-{number:03d}-page-{number}.md").write_text(text, encoding="utf-8")
        return self.root / "generated"
