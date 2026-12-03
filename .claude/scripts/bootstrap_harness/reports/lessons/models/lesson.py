from __future__ import annotations

# Standard library imports
from dataclasses import dataclass
from typing import Tuple

# First-party imports
from bootstrap_harness.reports.lessons.models.enums import LessonStatus


@dataclass(frozen=True)
class Lesson:
    """One problem the harness caused or let through, and what was done about it (TKT-22).

    Attributes:
        number (int): Its number, which never changes and is never reused.
        title (str): What went wrong, in one sentence.
        date (str): The day it was first met, ``YYYY-MM-DD``.
        status (LessonStatus): Where it stands.
        seen (str): Where it was met: the ticket, the run, the command.
        what (str): What happened.
        cause (str): Why it happened.
        fix (str): What fixes it, empty while there is none.
        tests (Tuple[str, ...]): The tests that fail without the fix, relative to the root.
        rules (Tuple[str, ...]): The TKT rules that list those tests among their enforcers.
    """

    number: int
    title: str
    date: str
    status: LessonStatus
    seen: str
    what: str
    cause: str
    fix: str
    tests: Tuple[str, ...]
    rules: Tuple[str, ...]

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def ident(self) -> str:
        """Return the lesson's ID, ``L-<nn>``.

        Returns:
            str: The ID.
        """
        return f"L-{self.number:02d}"
