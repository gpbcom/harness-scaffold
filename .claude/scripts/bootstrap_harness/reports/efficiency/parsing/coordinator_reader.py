from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText


class CoordinatorReader:
    """The coordinator's work of a phase, as ``progress.py coordinator`` writes it (TKT-10, TKT-30).

    Attributes:
        progress (ProgressText): Reads the text of ``PROGRESS.md``.
        logger (Logger): Logger instance.
    """

    TOKEN_NAMES: ClassVar[Tuple[str, ...]] = ("in", "out", "cache_write", "cache_read")
    WORK_FILE: ClassVar[str] = "HARNESS-WORK-P{number}.md"
    WORK_KINDS: ClassVar[Tuple[Tuple[str, str], ...]] = (("🧰", "harness"), ("🎫", "tickets"), ("⚪", "other"))

    def __init__(self, progress: Optional[ProgressText] = None, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            progress (Optional[ProgressText]): Reads the text of ``PROGRESS.md``. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.progress = progress if progress else ProgressText()

    ############################
    # Publicly Exposed Methods #
    ############################

    def coordinator(self, text: str) -> JsonTypes.Object:
        """Return the coordinator's work of a phase, written by ``progress.py coordinator`` (TKT-10, TKT-30).

        Args:
            text (str): The text.

        Returns:
            JsonTypes.Object: Coordinator's work of a phase, written by ``progress.py coordinator`` (TKT-10, TKT-30).

        Notes:
            The figures are between the ``<!-- coordinator -->`` markers: the measures, then one row per kind of work (harness
            and fix branches, the tickets' branch, the rest) with its active time and tokens.
        """  # noqa: E501
        self.logger.debug(
            "Returning the coordinator's work of a phase, written by ``progress.py coordinator`` (TKT-10, TKT-30)."
        )
        block = text.split("<!-- coordinator -->", 1)[1].split("<!-- /coordinator -->", 1)[0] if text else ""
        measures: Dict[str, str] = {}
        work: Dict[str, JsonTypes.Object] = {}
        for line in block.splitlines():
            if not line.startswith("|") or re.match(r"^\|\s*-{3}", line):
                continue
            row = self.progress.cells(line)
            if len(row) == 2:
                measures[row[0]] = row[1]
            kind = next((name for icon, name in self.WORK_KINDS if row[0].startswith(icon)), "")
            if kind and len(row) == 7:
                work[kind] = {
                    "active_s": self.progress.seconds(row[1]),
                    "tokens": dict(
                        zip(
                            (*self.TOKEN_NAMES, "total"), (self.progress.tokens(cell) for cell in row[2:]), strict=False
                        )
                    ),
                }

        return {
            "found": bool(block.strip()),
            "from": self.progress.measure(measures, "From"),
            "to": self.progress.measure(measures, "To"),
            "sessions": int(self.progress.measure(measures, "Main sessions") or 0),
            "agents": int(self.progress.measure(measures, "Helper agents") or 0),
            "active_s": self.progress.seconds(self.progress.measure(measures, "Active time")),
            "tokens_total": self.progress.tokens(self.progress.measure(measures, "Tokens")),
            "work": work,  # type: ignore
        }
