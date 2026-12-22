from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from operator import attrgetter
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.model.module.ticket.timing.call.exception import SEInvalidAgentCallException
from hscaffold.module.document.heading.heading import DocumentHeading
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.timing.exception import SETicketTimingUnreadable


class TicketTimings:
    """The timings and tokens section of the ``PROGRESS.md`` of a ticket.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the file.
        HEADING (ClassVar[str]): The heading of the section.
        NOT_KNOWN (ClassVar[str]): The cell of tokens that are not known.
        MOMENT_FORMAT (ClassVar[str]): The format of a UTC time in a row.
        CALLS_HEADER (ClassVar[str]): The header line of the table of calls.
        CALLS_SEPARATOR (ClassVar[str]): The separator line of the table of calls.
        TOTALS_HEADER (ClassVar[str]): The header line of the table of totals.
        TOTALS_SEPARATOR (ClassVar[str]): The separator line of the table of totals.
        CELLS (ClassVar[int]): The number of cells of a row of calls.
        folder (Path): The folder of the ticket.
        path (Path): The file, in the folder.
        text_file (TextFile): The reader and writer of the text.
        heading (DocumentHeading): Compares headings by their words.
        logger (Logger): The logger of the class.

    Notes:
        - One row is kept per agent call, and a call id is never written twice.
        - Tokens that are not known are written ``not known`` and never estimated.
        - Every other line of the file is kept as it is.
        - **No ticket text is logged**, only counts and paths.
    """

    FILE_NAME: ClassVar[str] = "PROGRESS.md"
    HEADING: ClassVar[str] = "## Timings"
    NOT_KNOWN: ClassVar[str] = "not known"
    MOMENT_FORMAT: ClassVar[str] = "%Y-%m-%dT%H:%M:%SZ"
    CALLS_HEADER: ClassVar[str] = "| Call | Task | Agent | Started | Ended | Duration (s) | Tokens |"
    CALLS_SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- | --- | --- | --- |"
    TOTALS_HEADER: ClassVar[str] = "| Agent | Calls | Duration (s) | Tokens |"
    TOTALS_SEPARATOR: ClassVar[str] = "| --- | --- | --- | --- |"
    CELLS: ClassVar[int] = 7

    def __init__(
        self,
        folder: Path,
        text_file: Optional[TextFile] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the timings of a ticket.

        Args:
            folder (Path): The folder of the ticket.
            text_file (Optional[TextFile]): The reader and writer to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.folder = folder
        self.path = folder / self.FILE_NAME
        self.text_file = text_file if text_file else TextFile()
        self.heading = DocumentHeading()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _lines(self) -> List[str]:
        """Read the lines of the file.

        Returns:
            List[str]: The lines, empty when the file is absent.
        """
        if not self.path.exists():
            self.logger.debug("%s is absent.", self.path)
            return []
        return self.text_file.read(self.path).split(TextFile.LINE_END)

    def _bounds(self, lines: List[str]) -> Optional[List[int]]:
        """Find the bounds of the section.

        Args:
            lines (List[str]): The lines of the file.

        Returns:
            Optional[List[int]]: The index of the heading and of the next ``## `` line or the end, or ``None``.
        """
        found = [index for index, line in enumerate(lines) if self.heading.same(line, self.HEADING)]
        if not found:
            self.logger.debug("No %s section.", self.HEADING)
            return None
        start = found[0]
        end = len(lines)
        for index in range(start + 1, len(lines)):
            if lines[index].startswith("## "):
                end = index
                break
        return [start, end]

    def _unreadable(self) -> SETicketTimingUnreadable:
        """Build the error of a row that cannot be read.

        Returns:
            SETicketTimingUnreadable: The error to raise.
        """
        return SETicketTimingUnreadable(
            f"A row of the timings of {self.path} cannot be read.",
            "Fix the row or remove it, then record the call again.",
        )

    def _cell(self, tokens: Optional[Dict[str, int]]) -> str:
        """Write a tokens cell.

        Args:
            tokens (Optional[Dict[str, int]]): The tokens per model, or ``None`` when not known.

        Returns:
            str: ``not known``, ``0`` or the models sorted by name.
        """
        if tokens is None:
            self.logger.debug("The tokens are not known.")
            return self.NOT_KNOWN
        if not tokens:
            self.logger.debug("The call used no token.")
            return "0"
        return ", ".join(f"{name}: {tokens[name]}" for name in sorted(tokens))

    def _tokens(self, cell: str) -> Optional[Dict[str, int]]:
        """Read a tokens cell.

        Args:
            cell (str): The cell.

        Returns:
            Optional[Dict[str, int]]: The tokens per model, or ``None`` when not known.

        Notes:
            - A cell that is not of the written forms makes ``int`` raise ``ValueError``, which the caller turns into
              an unreadable error.
        """
        if cell == self.NOT_KNOWN:
            self.logger.debug("The tokens are not known.")
            return None
        if cell == "0":
            self.logger.debug("The call used no token.")
            return {}
        tokens: Dict[str, int] = {}
        for part in cell.split(", "):
            name, _, count = part.partition(": ")
            tokens[name] = int(count)
        return tokens

    def _moment(self, cell: str) -> datetime:
        """Read a time cell.

        Args:
            cell (str): The cell.

        Returns:
            datetime: The time, in UTC.
        """
        return datetime.strptime(cell, self.MOMENT_FORMAT).replace(tzinfo=UTC)

    def _call(self, row: str) -> AgentCall:
        """Read a row of the table of calls.

        Args:
            row (str): The row.

        Returns:
            AgentCall: The call.

        Raises:
            SETicketTimingUnreadable: If the row cannot be read back into a call.
        """
        cells = [cell.strip() for cell in row.strip().strip("|").split("|")]
        self.logger.debug("Reading a row of %d cells.", len(cells))
        if len(cells) != self.CELLS:
            self.logger.error("Cannot read a row of %d cells in the timings of %s.", len(cells), self.path)
            raise self._unreadable()
        try:
            return AgentCall.model_validate(
                {
                    "call-id": cells[0],
                    "task": cells[1],
                    "agent": cells[2],
                    "started": self._moment(cells[3]),
                    "ended": self._moment(cells[4]),
                    "tokens": self._tokens(cells[6]),
                }
            )
        except (ValueError, ValidationError, SEInvalidAgentCallException) as error:
            self.logger.error("Cannot read a row of the timings of %s.", self.path)
            raise self._unreadable() from error

    ############################
    # Publicly Exposed Methods #
    ############################

    def calls(self) -> List[AgentCall]:
        """Read the calls of the section.

        Returns:
            List[AgentCall]: The calls, in file order, empty when the file or the section is absent.

        Raises:
            SETicketTimingUnreadable: If a row of the table of calls cannot be read back.
        """
        lines = self._lines()
        bounds = self._bounds(lines)
        if bounds is None:
            return []
        rows: List[str] = []
        inside = False
        for line in lines[bounds[0] + 1 : bounds[1]]:
            if line == self.CALLS_HEADER:
                inside = True
            elif inside and line.startswith("|") and line != self.CALLS_SEPARATOR:
                rows.append(line)
            elif inside and not line.startswith("|"):
                break
        calls = [self._call(row) for row in rows]
        self.logger.debug("Read %d calls from %s.", len(calls), self.path)
        return calls

    def totals(self, calls: Sequence[AgentCall]) -> Dict[str, Optional[Dict[str, int]]]:
        """Sum the tokens of each agent.

        Args:
            calls (Sequence[AgentCall]): The calls.

        Returns:
            Dict[str, Optional[Dict[str, int]]]: Per agent, in sorted order, the summed tokens per model, or ``None``
                as soon as one of its calls has tokens that are not known.
        """
        sums: Dict[str, Optional[Dict[str, int]]] = {}
        for agent in sorted({call.agent for call in calls}):
            total: Optional[Dict[str, int]] = {}
            for call in calls:
                if call.agent != agent:
                    continue
                if call.tokens is None or total is None:
                    total = None
                    continue
                for model, count in call.tokens.items():
                    total[model] = total.get(model, 0) + count
            sums[agent] = total
        self.logger.debug("Summed the tokens of %d agents.", len(sums))
        return sums

    def durations(self, calls: Sequence[AgentCall]) -> Dict[str, int]:
        """Sum the whole seconds of each agent.

        Args:
            calls (Sequence[AgentCall]): The calls.

        Returns:
            Dict[str, int]: Per agent, in sorted order, the sum of ``int(call.duration_s)``.
        """
        sums = {agent: 0 for agent in sorted({call.agent for call in calls})}
        for call in calls:
            sums[call.agent] += int(call.duration_s)
        self.logger.debug("Summed the durations of %d agents.", len(sums))
        return sums

    def section(self, calls: Sequence[AgentCall]) -> str:
        """Write the section.

        Args:
            calls (Sequence[AgentCall]): The calls.

        Returns:
            str: The heading, the table of calls and the table of totals, ending with one line feed.
        """
        ordered = sorted(calls, key=attrgetter("started", "call_id"))
        lines = [self.HEADING, "", self.CALLS_HEADER, self.CALLS_SEPARATOR]
        for call in ordered:
            lines.append(
                f"| {call.call_id} | {call.task} | {call.agent} | {call.started.strftime(self.MOMENT_FORMAT)} "
                f"| {call.ended.strftime(self.MOMENT_FORMAT)} | {int(call.duration_s)} | {self._cell(call.tokens)} |"
            )
        lines.extend(["", self.TOTALS_HEADER, self.TOTALS_SEPARATOR])
        durations = self.durations(calls)
        totals = self.totals(calls)
        for agent in durations:
            count = len([call for call in calls if call.agent == agent])
            lines.append(f"| {agent} | {count} | {durations[agent]} | {self._cell(totals[agent])} |")
        self.logger.debug("Wrote a section of %d calls.", len(ordered))
        return TextFile.LINE_END.join(lines) + TextFile.LINE_END

    def record(self, call: AgentCall) -> bool:
        """Record one agent call.

        Args:
            call (AgentCall): The call, its times truncated to the whole second.

        Returns:
            bool: ``False`` when a recorded call has the same id, and the file is left as it is, else ``True``.
        """
        recorded = self.calls()
        if any(known.call_id == call.call_id for known in recorded):
            self.logger.debug("A call with this id is already recorded in %s.", self.path)
            return False
        whole = call.model_copy(
            update={
                "started": call.started.replace(microsecond=0),
                "ended": call.ended.replace(microsecond=0),
            }
        )
        if not self.path.exists():
            TicketProgressFile(self.folder).create()
        text = self.section([*recorded, whole]).rstrip(TextFile.LINE_END).split(TextFile.LINE_END)
        lines = self._lines()
        bounds = self._bounds(lines)
        if bounds is None:
            while lines and lines[-1] == "":
                lines.pop()
            lines = [*lines, "", *text, ""]
        else:
            after = lines[bounds[1] :]
            lines = [*lines[: bounds[0]], *text, "", *after] if after else [*lines[: bounds[0]], *text, ""]
        self.text_file.write(self.path, TextFile.LINE_END.join(lines))
        self.logger.info("Recorded a call, %d in all, in %s.", len(recorded) + 1, self.path)
        return True
