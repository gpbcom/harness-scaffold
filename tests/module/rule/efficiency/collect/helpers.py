from __future__ import annotations

# Standard library imports
import io
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.ticket.timing.call.call import AgentCall
from hscaffold.module.rule.efficiency.collect.collect import EfficiencyCollection
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.ticket.phase.end.end import PhaseEnd
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.timing.timing import TicketTimings


class SampleProject:
    """A sample project in a folder: a roadmap of phase 9 with 30 tickets, each with 20 timed calls and events.

    Attributes:
        PHASE (ClassVar[str]): The phase of the sample.
        TICKET_COUNT (ClassVar[int]): The number of tickets of the phase.
        CALL_COUNT (ClassVar[int]): The number of calls recorded for a timed ticket.
        CALL_DURATION_S (ClassVar[int]): The duration of each call, in seconds.
        TOKENS (ClassVar[Dict[str, int]]): The tokens of each call, per model.
        DONE_COUNT (ClassVar[int]): The number of tickets the done stand-in lists, the first ones.
        root (Path): The project root.
        stream (io.StringIO): What the console printed.
        ended (List[str]): The phases the phase-end stand-in was asked to end.
    """

    PHASE: ClassVar[str] = "P9"
    TICKET_COUNT: ClassVar[int] = 30
    CALL_COUNT: ClassVar[int] = 20
    CALL_DURATION_S: ClassVar[int] = 60
    TOKENS: ClassVar[Dict[str, int]] = {"model-a": 10, "model-b": 5}
    DONE_COUNT: ClassVar[int] = 15
    PHASES: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    PAGE: ClassVar[str] = "09-p9-sample.md"
    END_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

    class StandInDone(DoneTickets):
        """A done-ness reader that lists the tickets it was given, and reads no Git history."""

        def __init__(self, root: Path, tickets: Set[str]) -> None:
            self.root = root
            self.tickets = tickets

        async def done(self) -> Set[str]:
            return set(self.tickets)

    class StandInPhaseEnd(PhaseEnd):
        """A phase end that records the phases it was asked to end and does nothing else."""

        def __init__(self, code: ExitCode) -> None:
            self.code = code
            self.phases: List[str] = []

        async def end_phase(self, phase: str) -> ExitCode:
            self.phases.append(phase)
            return self.code

    def __init__(self, root: Path) -> None:
        self.root = root
        self.stream = io.StringIO()
        self.phase_end = self.StandInPhaseEnd(self.END_CODE)

    def ids(self) -> List[str]:
        """Give the IDs of the phase's tickets, in number order."""
        return [f"T9.{number:02d}" for number in range(1, self.TICKET_COUNT + 1)]

    def done_ids(self) -> Set[str]:
        """Give the IDs the done stand-in lists."""
        return set(self.ids()[: self.DONE_COUNT])

    def folder(self, ticket: str) -> Path:
        """Give a ticket's folder."""
        return self.root / "docs" / "tickets" / ticket

    def _roadmap_lines(self) -> List[str]:
        rows = [f"| {ticket} Ticket {ticket} | Delivers {ticket} | `src/a/` | Done {ticket} |" for ticket in self.ids()]
        return [
            "# P9: Sample phase",
            "",
            "## Epics",
            "",
            "| ID | Epic | Delivers | Where | Tickets | Parallel |",
            "| --- | --- | --- | --- | --- | --- |",
            "| E9.1 | Orchestrator | The engine | `src/` | 30: T9.01 to T9.30 | Many |",
            "",
            "## Sprint plan",
            "",
            "| Sprint | Tickets | Goal | Demo |",
            "| --- | --- | --- | --- |",
            "| [S01](#s01) | T9.01 First | A goal | A demo |",
            "",
            '### <a id="s01"></a>S01: the first sprint',
            "",
            "| Ticket | Delivers | Where | Done when |",
            "| --- | --- | --- | --- |",
            *rows,
            "",
        ]

    def _write_roadmap(self) -> None:
        phases = self.root / self.PHASES
        (phases / "gantt").mkdir(parents=True, exist_ok=True)
        (phases / self.PAGE).write_text("\n".join(self._roadmap_lines()), encoding="utf-8")
        graph = {"tickets": {ticket: {"deps": [], "sprint": "S01"} for ticket in self.ids()}}
        (phases / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")

    def _call(self, ticket: str, index: int) -> AgentCall:
        started = datetime(2026, 1, 1, tzinfo=UTC) + timedelta(seconds=index * 100)
        return AgentCall.model_validate(
            {
                "call-id": f"{ticket}-call-{index:02d}",
                "task": f"K{index + 1:02d}",
                "agent": "implementer",
                "started": started,
                "ended": started + timedelta(seconds=self.CALL_DURATION_S),
                "tokens": dict(self.TOKENS),
            }
        )

    def _write_ticket(self, ticket: str, timed: bool) -> None:
        folder = self.folder(ticket)
        folder.mkdir(parents=True, exist_ok=True)
        TicketProgressFile(folder).create()
        if timed:
            timings = TicketTimings(folder)
            for index in range(self.CALL_COUNT):
                timings.record(self._call(ticket, index))
        progress = TicketProgressFile(folder)
        progress.add_event(f"Started {ticket}.")
        progress.add_event(f"Finished {ticket}.")

    def build(self, untimed: Optional[List[str]] = None) -> SampleProject:
        """Write the roadmap and the ticket folders, those named in ``untimed`` without any Timings row."""
        self._write_roadmap()
        for ticket in self.ids():
            self._write_ticket(ticket, ticket not in (untimed or []))
        return self

    def reader(self) -> PhaseFactsReader:
        """Give a facts reader whose done tickets are the stand-in's."""
        return PhaseFactsReader(self.root, done=self.StandInDone(self.root, self.done_ids()))

    def collection(self) -> EfficiencyCollection:
        """Give the collection, on a plain console that prints to ``stream``, and the stand-ins."""
        console = TerminalConsole(ModeProbe(plain=True, stdout=self.stream))
        return EfficiencyCollection(self.root, console, self.reader(), self.phase_end)

    def output(self) -> str:
        """Give everything the console printed."""
        return self.stream.getvalue()

    def tree(self) -> Dict[str, bytes]:
        """Give every file below the root with its bytes, to compare a tree before and after."""
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file()
        }
