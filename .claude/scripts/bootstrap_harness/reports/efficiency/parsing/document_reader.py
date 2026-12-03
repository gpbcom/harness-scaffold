from __future__ import annotations

# Standard library imports
import json
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText


class DocumentReader:
    """The ticket's other documents: ``REVIEW.md``, ``PLAN.md``, ``TICKET.md`` and the phase page.

    Attributes:
        progress (ProgressText): Reads the text of ``PROGRESS.md``.
        logger (Logger): Logger instance.
    """

    STEP_LABEL: ClassVar[Pattern[str]] = re.compile(r"^(K\d+|FIX-\S+) (\S+)( \(fix\))?$")
    RUNNER_STEPS: ClassVar[Tuple[str, ...]] = (
        "gate ",
        "plan check",
        "start rule",
        "done check",
        "check TICKET.md",
        "check PLAN.md",
        "docs check",
    )

    def __init__(self, progress: Optional[ProgressText] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            progress (Optional[ProgressText]): Reads the text of ``PROGRESS.md``. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.progress = progress if progress else ProgressText()

    ############################
    # Internal Helpers Methods #
    ############################

    def _bullets(self, text: str, heading: str) -> int:
        """Return how many bullets a section of the review holds.

        Args:
            text (str): The review.
            heading (str): The heading of the section.

        Returns:
            int: The number of lines that start with ``- ``.
        """
        return len(re.findall(r"^- ", self.progress.section(text, heading), re.MULTILINE))

    ############################
    # Publicly Exposed Methods #
    ############################

    def review(self, text: str) -> JsonTypes.Object:
        """Return the verdict of a ``REVIEW.md`` and its counts of assumptions accepted and follow-ups.

        Args:
            text (str): The text.

        Returns:
            JsonTypes.Object: Verdict of a ``REVIEW.md`` and its counts of assumptions accepted and follow-ups.
        """
        self.logger.debug(
            "Returning the verdict of a ``REVIEW.md`` and its counts of assumptions accepted and follow-ups."
        )
        verdict = re.search(r"^\*\*Verdict:\*\*\s*(.+?)(?: · |$)", text, re.MULTILINE)

        return {
            "found": bool(text),
            "verdict": verdict.group(1).strip() if verdict else "",
            "assumptions": self._bullets(text, "Assumptions accepted"),
            "follow_ups": self._bullets(text, "Follow-ups"),
        }

    def plan(self, text: str) -> JsonTypes.Object:
        """Return the tasks, waves and agents of the json block of a ``PLAN.md``.

        Args:
            text (str): The text.

        Returns:
            JsonTypes.Object: Tasks, waves and agents of the json block of a ``PLAN.md``.
        """
        self.logger.debug("Returning the tasks, waves and agents of the json block of a ``PLAN.md``.")
        blocks = re.findall(r"^```json[ \t]*\n(.*?)\n```[ \t]*$", text, re.DOTALL | re.MULTILINE)
        try:
            tasks = json.loads(blocks[-1]) if blocks else []
        except json.JSONDecodeError:
            tasks = []
        tasks = [task for task in tasks if isinstance(task, dict)] if isinstance(tasks, list) else []
        agents: Dict[str, int] = {}
        for task in tasks:
            agents[str(task.get("agent", "?"))] = agents.get(str(task.get("agent", "?")), 0) + 1
        waves = {int(task["wave"]) for task in tasks if str(task.get("wave", "")).isdigit()}
        return {"tasks": len(tasks), "waves": max(waves) if waves else 0, "agents": agents}  # type: ignore

    def step_kind(self, label: str) -> Tuple[str, bool]:
        """Return the kind of agent of a timings step (``K04 test-writer (fix)`` is a test-writer fix) and if it is a fix.

        Args:
            label (str): The label.

        Returns:
            Tuple[str, bool]: Kind of agent of a timings step (``K04 test-writer (fix)`` is a test-writer fix) and if it is a fix.
        """  # noqa: E501
        self.logger.debug("Returning the kind of agent of a timings step.")
        task = self.STEP_LABEL.match(label)
        if task:
            return task.group(2), bool(task.group(3))
        if label.startswith(self.RUNNER_STEPS) or label.startswith("scribe plan check"):
            return "runner", False
        head = label.split(" ", 1)[0]
        return head, " fix " in f" {label} "

    def title(self, folder: Path, ticket: str) -> str:
        """Return the title of a ticket, from the first heading of its ``TICKET.md`` without the ID.

        Args:
            folder (Path): The ticket's folder.
            ticket (str): The ticket ID.

        Returns:
            str: The title, or the ID when the ticket has no ``TICKET.md`` or no heading.
        """
        self.logger.debug(
            "Returning the title of a ticket, from the first heading of its ``TICKET.md`` without the ID."
        )
        path = folder / "TICKET.md"
        first = (
            next((line for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("# ")), "")
            if path.is_file()
            else ""
        )
        return first[2:].split(":", 1)[-1].strip() if first else ticket

    def phase_name(self, root: Path, number: int) -> str:
        """Return the phase's name from its roadmap page (``# 🛣️ P0: Foundations``), or an empty string.

        Args:
            root (Path): The root.
            number (int): The number.

        Returns:
            str: Phase's name from its roadmap page (``# 🛣️ P0: Foundations``), or an empty string.
        """
        self.logger.debug(
            "Returning the phase's name from its roadmap page (``# 🛣️ P0: Foundations``), or an empty string."
        )
        for path in (root / "docs/specs/00-vision/roadmap/phases").glob(f"[0-9][0-9]-p{number}-*.md"):
            found = re.search(rf"^# \S+ P{number}: (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)
            if found:
                return found.group(1).strip()
        return ""
