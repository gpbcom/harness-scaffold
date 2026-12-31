from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple


class PhaseReportChecker:
    """The shape of a harness-efficiency report: its title, callout, sections in order, levers and no placeholder.

    Attributes:
        SECTIONS (Tuple[str, ...]): The sections of a report, in order.
        PLACEHOLDERS (Tuple[re.Pattern[str], ...]): What a finished report never holds.
        LEVER_ROW (re.Pattern[str]): A row of the levers table, ``LV-P<n>-<nn>``.
        PRIORITIES (Tuple[str, ...]): The priority icons of a lever.
        QUEUES (str): The heading of what the tickets waited for, under the time.
        QUEUES_FIRST_PHASE (int): The first phase whose report must hold it: the earlier ones ran unmeasured.
        logger (Logger): Logger instance.
    """

    SECTIONS: ClassVar[Tuple[str, ...]] = (
        "## 📑 Table of contents",
        "## 📊 Phase at a glance",
        "## ⏱️ Where the time went",
        "## 🪙 Where the tokens went",
        "## 🔁 Rework",
        "## 🧱 Harness gaps met during the phase",
        "## 👤 The person's load",
        "## 🎛️ Levers to improve the harness",
        "## 📎 Data sources",
    )
    PLACEHOLDERS: ClassVar[Tuple[re.Pattern[str], ...]] = (
        re.compile(r"\{\{[^}]*\}\}"),
        re.compile(r"\bTODO\b"),
        re.compile(r"<!-- fill"),
    )
    LEVER_ROW: ClassVar[re.Pattern[str]] = re.compile(
        r"^\|\s*\*{0,2}(LV-P(\d+)-(\d{2}))\*{0,2}\s*\|(.*)$", re.MULTILINE
    )
    PRIORITIES: ClassVar[Tuple[str, ...]] = ("🔴", "🟡", "🟢")

    QUEUES: ClassVar[str] = "### 🚦 Queues"
    QUEUES_FIRST_PHASE: ClassVar[int] = 10

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the checker.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def report_problems(self, text: str, number: int) -> List[str]:
        """Return what a report lacks: its title, status callout, sections in order, levers, or a placeholder left.

        Args:
            text (str): The report.
            number (int): The phase it is the report of.

        Returns:
            List[str]: One sentence per problem, empty for a valid report.
        """
        found: List[str] = []
        lines = text.splitlines()
        title = next((line for line in lines if line.startswith("# ")), "")
        if f"P{number}" not in title:
            found.append(f"its title must name the phase P{number} (a '# ' line).")
        if not re.search(r"^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", text, re.MULTILINE):
            found.append("it has no status callout (a '> [!NOTE]' block under the title).")
        position = -1
        for section in self.SECTIONS:
            where = next((i for i, line in enumerate(lines) if line.strip() == section), -1)
            if where < 0:
                found.append(f"the section '{section}' is missing.")
            elif where < position:
                found.append(f"the section '{section}' is out of order.")
            else:
                position = where
        if number >= self.QUEUES_FIRST_PHASE and self.QUEUES not in (line.strip() for line in lines):
            found.append(f"the heading '{self.QUEUES}' is missing: the report says what the tickets waited for.")
        levers = list(self.LEVER_ROW.finditer(text))
        if not levers:
            found.append(f"the levers table has no lever (a row whose first cell is LV-P{number}-01).")
        for match in levers:
            if int(match.group(2)) != number:
                found.append(f"the lever {match.group(1)} names another phase than P{number}.")
            if not any(icon in match.group(4) for icon in self.PRIORITIES):
                found.append(f"the lever {match.group(1)} has no priority (🔴, 🟡 or 🟢).")
        ids = [match.group(1) for match in levers]
        if len(ids) != len(set(ids)):
            found.append("two levers share an ID.")
        for pattern in self.PLACEHOLDERS:
            for match in pattern.finditer(text):
                found.append(f"a placeholder is left: {match.group(0)!r}.")
        self.logger.debug("The report of P%d has %d problems.", number, len(found))
        return found
