from __future__ import annotations

# Standard library imports
import io
import json
from pathlib import Path
from typing import ClassVar, Dict, List

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.module.rule.efficiency.collect.collect import EfficiencyCollection
from hscaffold.module.rule.efficiency.epic.collect.collect import EpicEfficiencyCollection
from hscaffold.module.rule.efficiency.epic.fact.fact import EpicFactsReader
from hscaffold.module.rule.efficiency.epic.writing.writing import EpicReportWriting
from tests.module.rule.efficiency.fact.helpers import PHASES, a_call, a_done, with_timings


class EpicProject:
    """A sample project in a folder: a roadmap of two epics, PROGRESS.md timings and a done set.

    Attributes:
        FIRST (ClassVar[str]): The first epic, holding ``T1.01`` and ``T1.02``.
        SECOND (ClassVar[str]): The second epic, holding ``T1.03``.
        UNTIMED (ClassVar[str]): The ticket of the first epic that has no timings.
        MERGED (ClassVar[List[str]]): The tickets the done set lists.
        WRITING_CODE (ClassVar[ExitCode]): The code the stand-in writing returns.
        root (Path): The project root.
        stream (io.StringIO): What the console printed.
        writing (EpicProject.StandInWriting): The stand-in writing, which records the epics it was asked for.
    """

    FIRST: ClassVar[str] = "E1.1"
    SECOND: ClassVar[str] = "E1.2"
    UNTIMED: ClassVar[str] = "T1.02"
    MERGED: ClassVar[List[str]] = ["T1.01"]
    WRITING_CODE: ClassVar[ExitCode] = ExitCode.FAILURE

    class StandInWriting(EpicReportWriting):
        """An epic report writing that records the epics it was asked for and returns a fixed code."""

        def __init__(self, code: ExitCode) -> None:
            self.code = code
            self.epics: List[str] = []

        async def write(self, epic: str) -> ExitCode:
            self.epics.append(epic)
            return self.code

    def __init__(self, root: Path) -> None:
        self.root = root
        self.stream = io.StringIO()
        self.writing = self.StandInWriting(self.WRITING_CODE)

    def _page(self) -> str:
        rows = "".join(
            f"| {ticket} Sample ticket {ticket} | Delivers a sample. | `src/sample/` | It passes. |\n"
            for ticket in ("T1.01", "T1.02", "T1.03")
        )
        return (
            "# P1: Sample\n\n"
            '## <a id="epics"></a>Epics\n\n'
            "| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            "| E1.1 | First epic | A sample | `src/sample/` | 2: T1.01 to T1.02 | One |\n"
            "| E1.2 | Second epic | A sample | `src/sample/` | 1: T1.03 | One |\n\n"
            '### <a id="s01"></a>S01: Sample\n\n'
            "| Ticket | Delivers | Where | Done when |\n"
            "| --- | --- | --- | --- |\n" + rows
        )

    def build(self) -> EpicProject:
        """Write the roadmap of two epics and the PROGRESS.md of each ticket, without timings for ``UNTIMED``."""
        phases = self.root / PHASES
        (phases / "gantt").mkdir(parents=True, exist_ok=True)
        (phases / "01-p1-sample.md").write_text(self._page(), encoding="utf-8")
        graph = {"tickets": {ticket: {"deps": [], "sprint": "S01"} for ticket in ("T1.01", "T1.02", "T1.03")}}
        (phases / "gantt" / "ticket-graph.json").write_text(json.dumps(graph), encoding="utf-8")
        for index, ticket in enumerate(("T1.01", "T1.02", "T1.03")):
            calls = (
                [] if ticket == self.UNTIMED else [a_call(f"{ticket}-c1", seconds=60 + index, tokens={"m": 10 + index})]
            )
            with_timings(self.root, ticket, calls, [f"Started {ticket}."])
        return self

    def reader(self) -> EpicFactsReader:
        """Give an epic facts reader whose done tickets are the merged ones of a real repository."""
        return EpicFactsReader(self.root, done=a_done(self.root, self.MERGED))

    def phase_collection(self) -> EfficiencyCollection:
        """Give the phase collection, on a plain console that prints to ``stream``."""
        console = TerminalConsole(ModeProbe(plain=True, stdout=self.stream))
        return EfficiencyCollection(self.root, console, self.reader())

    def collection(self) -> EpicEfficiencyCollection:
        """Give the epic collection, on a plain console that prints to ``stream``, with the stand-in writing."""
        console = TerminalConsole(ModeProbe(plain=True, stdout=self.stream))
        reader = self.reader()
        return EpicEfficiencyCollection(
            self.root,
            console,
            reader,
            EfficiencyCollection(self.root, console, reader),
            self.writing,
        )

    def output(self) -> str:
        """Give everything the console printed."""
        return self.stream.getvalue()

    def tree(self) -> Dict[str, bytes]:
        """Give every file below the root but Git's own with its bytes, to compare a tree before and after."""
        return {
            path.relative_to(self.root).as_posix(): path.read_bytes()
            for path in sorted(self.root.rglob("*"))
            if path.is_file() and ".git" not in path.relative_to(self.root).parts
        }
