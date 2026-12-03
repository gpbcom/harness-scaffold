from __future__ import annotations

# Standard library imports
import re
import time
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.reports.progress.timings.timings_report import TimingsReport


class RunningForSection:
    """The ⏱️ Running for section of the progress report: how long each running ticket has been worked (TKT-9).

    Attributes:
        RUN_LINE (re.Pattern[str]): The heading of one ``ticket-run`` in the timings: its start and its span.
        SPAN_PART (re.Pattern[str]): One part of a span, such as ``4m`` in ``1h04m05s``.
        UNITS_S (Dict[str, int]): The seconds of each unit of a span.
        timings (TimingsReport): Measures a ticket's runs from their transcripts (TKT-10).
        formatter (ProgressFormat): Writes the times.
        logger (Logger): Logger instance.

    Notes:
        The figures come from ``progress.py timings --ticket <ID>`` (its ``### N. ticket-run · start to end · ⏱️``
        lines), never from guesses on the journals' files, which missed runs.
    """

    RUN_LINE: ClassVar[re.Pattern[str]] = re.compile(
        r"^### \d+\. ticket-run · (\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) to \S+ · ⏱️ (\S+)$", re.M
    )
    SPAN_PART: ClassVar[re.Pattern[str]] = re.compile(r"(\d+)([hms])")
    UNITS_S: ClassVar[Dict[str, int]] = {"h": 3600, "m": 60, "s": 1}

    def __init__(
        self,
        timings: Optional[TimingsReport] = None,
        formatter: Optional[ProgressFormat] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the section.

        Args:
            timings (Optional[TimingsReport]): Measures a ticket's runs. Defaults to a new one.
            formatter (Optional[ProgressFormat]): Writes the times. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.timings = timings if timings else TimingsReport(logger=self.logger)
        self.formatter = formatter if formatter else ProgressFormat(self.logger)

    ############################
    # Publicly Exposed Methods #
    ############################

    def summary(self, timings: str) -> str:
        """Return a ticket's ``ticket-run`` runs in one line, from its timings.

        Args:
            timings (str): The Markdown of ``TimingsReport.render``.

        Returns:
            str: Its first start, how long ago, its runs and the time agents worked over them, or ``no timing yet``.
        """
        self.logger.debug("Returning a ticket's ``ticket-run`` runs in one line, from its timings.")
        runs = self.RUN_LINE.findall(timings)
        if not runs:
            return "no ticket-run timing yet"
        worked = sum(
            int(value) * self.UNITS_S[unit] for _, span in runs for value, unit in self.SPAN_PART.findall(span)
        )
        first = datetime.strptime(runs[0][0], "%Y-%m-%d %H:%M:%S")
        since = self.formatter.span(time.time() - first.timestamp())
        return (
            f"first run {runs[0][0][:16]} ({since} ago) · 🔁 {len(runs)} run(s) · 🤖 worked "
            f"{self.formatter.span(worked)} in total"
        )

    def lines(self, tickets: List[str]) -> List[str]:
        """Return the ⏱️ Running for section.

        Args:
            tickets (List[str]): The running tickets.

        Returns:
            List[str]: One line per ticket, or one line saying none runs.
        """
        self.logger.debug("Returning the ⏱️ Running for section.")
        if not tickets:
            return ["💤 no ticket is running"]
        return [f"- ⏱️ {ticket}: {self.summary(self.timings.render(ticket))}" for ticket in tickets]
