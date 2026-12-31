from __future__ import annotations

# Standard library imports
import json
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# First-party imports
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_page import PlanPage
from bootstrap_harness.plans.rendering.plan_reader import PlanReader
from bootstrap_harness.reports.progress.events.events_log import EventsLog
from bootstrap_harness.reports.progress.models.events.event_row import EventRow
from bootstrap_harness.tickets.tree.state.ticket_states import TicketStates


class PlanAdditions:
    """The record of the paths a fixer added under its task's folders: in ``PLAN.md`` and in 📝 Events (TKT-3, TKT-19).

    Attributes:
        EVENT (str): The event of one path added, with the path and the task.
        ADOPTED (str): The event of one file no task owned, given to the task that needed it (LV-P0-02).
        RESULT (str): The result of that event.
        EVENT_TIME (str): The time format of an event row, to the minute.
        states (TicketStates): Finds the ticket's folder.
        reader (PlanReader): Reads the task graph.
        page (PlanPage): Renders the plan again, as ``plan.py render`` does.
        events (EventsLog): Writes the 📝 Events rows, as ``progress.py event`` does.
        logger (Logger): Logger instance.

    Notes:
        - Each path is appended to its task's ``files`` in the json block, and the readable view is rendered again
          from it, so that ``check_plan.py``, ``plan.py check``, the start rule's file lock and the owners of the fix
          rounds see the path as the task's. **The status line is never touched**: the person's approval (TKT-3)
          covers a path under the folders the task already owns.
        - A file ``adopt`` gives is also listed under the task's ``adopted``, so that ``check_plan.py`` asks no pinned
          interface for it.
        - **A path the task already lists is not added again, nor its event written** (TKT-23): integrating the same
          hand-off twice changes nothing the second time.
        - A plan whose view cannot be rendered keeps its json block changed and its view as it was, with a note in
          the log: ``plan.py render`` then says what is wrong.
    """

    EVENT: ClassVar[str] = "Fixer added {path} to {task}"
    ADOPTED: ClassVar[str] = "No task owned {path}: given to {task}"
    RESULT: ClassVar[str] = "\N{HEAVY PLUS SIGN} added"
    EVENT_TIME: ClassVar[str] = "%Y-%m-%d %H:%M"

    def __init__(
        self,
        states: Optional[TicketStates] = None,
        reader: Optional[PlanReader] = None,
        page: Optional[PlanPage] = None,
        events: Optional[EventsLog] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the record.

        Args:
            states (Optional[TicketStates]): Finds the ticket's folder. Defaults to new ones.
            reader (Optional[PlanReader]): Reads the task graph. Defaults to a new one.
            page (Optional[PlanPage]): Renders the plan. Defaults to a new one.
            events (Optional[EventsLog]): Writes the event rows. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.states = states if states else TicketStates()
        self.reader = reader if reader else PlanReader()
        self.page = page if page else PlanPage()
        self.events = events if events else EventsLog()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def record(self, top: Path, ticket: str, added: Dict[str, str], event: str = EVENT) -> List[Dict[str, str]]:
        """Append each path to its task's files in ``PLAN.md``, render the plan again, and write one event per path.

        Args:
            top (Path): The ticket's home.
            ticket (str): The ticket ID.
            added (Dict[str, str]): Each path with the task it is added to.
            event (str): The event of one path, ``EVENT`` or ``ADOPTED``, with ``{path}`` and ``{task}``.

        Returns:
            List[Dict[str, str]]: Each path added, with its ``task`` and ``file``, none when the task listed it.
        """
        folder = top / self.states.ticket_folder(ticket)
        path = folder / "PLAN.md"
        if not added or not path.is_file():
            return []
        text = path.read_text(encoding="utf-8")
        block, graph = self.reader.read_graph(text)
        by_id = {str(item.get("id")): item for item in graph}
        recorded: List[Dict[str, str]] = []
        for name, task in sorted(added.items()):
            item = by_id.get(task)
            files = item.get("files") if item else None
            if not isinstance(files, list) or name in files:
                continue
            files.append(name)
            if event == self.ADOPTED and item is not None:
                given = item.get("adopted")
                item["adopted"] = [*(given if isinstance(given, list) else []), name]
            recorded.append({"task": task, "file": name, "agent": str(item.get("agent") or "") if item else ""})
        if not recorded:
            self.logger.debug("The plan of %s already lists every path added.", ticket)
            return []
        pretty = json.dumps(graph, indent=2, ensure_ascii=False)
        text = text[: block.start(1)] + pretty + text[block.end(1) :]
        try:
            text = self.page.render(text)
        except SEPlanError as error:
            self.logger.warning("The plan of %s was not rendered again (%s): run plan.py render.", ticket, error)
        path.write_text(text, encoding="utf-8")
        when = time.strftime(self.EVENT_TIME)
        rows = [
            EventRow(when, event.format(path=entry["file"], task=entry["task"]), entry["agent"], self.RESULT)
            for entry in recorded
        ]
        self.events.add_events(ticket, rows, folder / "PROGRESS.md")
        self.logger.info("Added %d paths to the plan of %s.", len(recorded), ticket)
        return [{"task": entry["task"], "file": entry["file"]} for entry in recorded]
