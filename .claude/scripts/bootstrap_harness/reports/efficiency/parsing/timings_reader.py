from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.efficiency.parsing.progress_text import ProgressText


class TimingsReader:
    """The timings block of a ``PROGRESS.md``, as written by ``progress.py timings`` (TKT-10).

    Attributes:
        progress (ProgressText): Reads the text of ``PROGRESS.md``.
        logger (Logger): Logger instance.
    """

    TOKEN_NAMES: ClassVar[Tuple[str, ...]] = ("in", "out", "cache_write", "cache_read")
    RUN_HEADING: ClassVar[Pattern[str]] = re.compile(r"^### (\d+)\. (\S+) · (\S+ \S+) to (\S+) · ⏱️ (\S+)$")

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

    def timings(self, text: str) -> JsonTypes.Object:
        """Return the timings block of a ``PROGRESS.md``, as written by ``progress.py timings`` (TKT-10).

        Args:
            text (str): The text.

        Returns:
            JsonTypes.Object: Timings block of a ``PROGRESS.md``, as written by ``progress.py timings`` (TKT-10).
        """
        self.logger.debug(
            "Returning the timings block of a ``PROGRESS.md``, as written by ``progress.py timings`` (TKT-10)."
        )
        block = (
            text.split("<!-- timings -->", 1)[1].split("<!-- /timings -->", 1)[0] if "<!-- timings -->" in text else ""
        )
        measures: Dict[str, str] = {}
        by_model: Dict[str, Dict[str, int]] = {}
        runs: List[JsonTypes.Object] = []
        current: Optional[JsonTypes.Object] = None
        for line in block.splitlines():
            heading = self.RUN_HEADING.match(line)
            if heading:
                current = {
                    "number": int(heading.group(1)),
                    "workflow": heading.group(2),
                    "start": heading.group(3),
                    "elapsed_s": self.progress.seconds(heading.group(5)),
                    "phases": [],
                    "steps": [],
                }
                runs.append(current)
                continue
            if not line.startswith("|") or re.match(r"^\|\s*-{3}", line):
                continue
            row = self.progress.cells(line)
            if current is None and len(row) == 2:
                measures[row[0]] = row[1]
            elif current is None and len(row) == 6 and row[0] not in ("Model", "**All models**"):
                by_model[row[0]] = dict(
                    zip((*self.TOKEN_NAMES, "total"), (self.progress.tokens(cell) for cell in row[1:]), strict=False)
                )
            elif current is not None and len(row) == 5 and row[0] != "Phase":
                current["phases"].append(  # type: ignore
                    {"phase": row[0], "elapsed_s": self.progress.seconds(row[3]), "steps": int(row[4] or 0)}
                )  # type: ignore
            elif current is not None and len(row) == 10 and row[0] != "Step":
                icon, _, label = row[0].partition(" ")
                current["steps"].append(  # type: ignore
                    {
                        "icon": icon,
                        "label": label,
                        "model": row[1],
                        "elapsed_s": self.progress.seconds(row[4]),
                        "tokens": dict(
                            zip(
                                (*self.TOKEN_NAMES, "total"),
                                (self.progress.tokens(cell) for cell in row[5:]),
                                strict=False,
                            )
                        ),
                    }
                )

        return {
            "found": bool(block.strip()),
            "started": self.progress.measure(measures, "Ticket started"),
            "last_activity": self.progress.measure(measures, "Last activity"),
            "overall_s": self.progress.seconds(self.progress.measure(measures, "Overall ticket time")),
            "agent_s": self.progress.seconds(self.progress.measure(measures, "Time with agents working")),
            "between_s": self.progress.seconds(self.progress.measure(measures, "Time between runs")),
            "runs": int(self.progress.measure(measures, "Workflow runs") or 0),
            "tokens_total": self.progress.tokens(self.progress.measure(measures, "Tokens consumed")),
            "context_first_call": self.context_sizes(self.progress.measure(measures, "Context of a step's first call")),  # type: ignore
            "by_model": by_model,  # type: ignore
            "run_list": runs,  # type: ignore
        }

    def context_sizes(self, text: str) -> Optional[Dict[str, int]]:
        """Return the smallest, median and largest context of the steps' first calls (``34k · 37k · 54k``), or None.

        Args:
            text (str): The text.

        Returns:
            Optional[Dict[str, int]]: Smallest, median and largest context of the steps' first calls (``34k · 37k · 54k``), or None.
        """  # noqa: E501
        self.logger.debug("Returning the smallest.")
        parts = [part.strip() for part in text.split("·")]
        if len(parts) != 3 or not all(re.fullmatch(r"[\d.]+[kM]", part) for part in parts):
            return None
        return dict(
            zip(("smallest", "median", "largest"), (self.progress.tokens(part) for part in parts), strict=False)
        )
