from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set

# First-party imports
from bootstrap_harness.layout.mergeable_files import MergeableFiles
from bootstrap_harness.layout.model_importer_areas import ModelImporterAreas
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.phases.phase_gate import PhaseGate
from bootstrap_harness.tickets.group.done_tickets import DoneTickets
from bootstrap_harness.tickets.start.checkout.missing_prerequisites import MissingPrerequisites
from bootstrap_harness.tickets.start.live_workflows import LiveWorkflows
from bootstrap_harness.tickets.start.ticket_graph_file import TicketGraphFile
from bootstrap_harness.tickets.start.ticket_ledger import TicketLedger
from bootstrap_harness.tickets.start.ticket_plans import TicketPlans
from bootstrap_harness.tickets.tree.state.ticket_homes import TicketHomes


class StartRule:
    """The start rule (TKT-16, TKT-30): why a ticket may not start yet, one sentence each.

    Attributes:
        SAME_AREA (str): What ``overlap`` returns for two tickets that change one area.
        graph_file (TicketGraphFile): Reads the ticket graph.
        ledger (TicketLedger): Reads where each ticket stands.
        plans (TicketPlans): Reads the files each plan changes.
        done (DoneTickets): The definition of done (TKT-23).
        gate (PhaseGate): Holds a later phase until the harness-efficiency report of a done phase is valid (TKT-30).
        workflows (LiveWorkflows): Reads the ``ticket-run`` workflows live now, whose tickets are not recorded yet.
        model_areas (ModelImporterAreas): The areas a change to a module of ``erp_models`` reaches.
        mergeable (MergeableFiles): Says which files two tickets in two worktrees may both change.
        missing (MissingPrerequisites): Reads the merged prerequisites the ticket's checkout does not hold yet.
        logger (Logger): Logger instance.

    Notes:
        - A ticket waits for a prerequisite that is not done (merged on ``origin/develop``, committed on
          ``feature/tickets`` with its pull request open, or in ``done_tickets()``: its issue closed on GitHub, TKT-23),
          for an open ticket that changes one of the same areas (area
          lock), for a ticket open or committed and not merged yet whose plan changes one of the files of its plan
          (file lock), and for the external item its ``field`` entry follows.
        - **A ticket never starts in a checkout that lacks one of its merged prerequisites** (``MissingPrerequisites``,
          stale base): T3.12 passed ``check`` once T3.11 was merged, while ``feature/tickets`` still lacked it, and its
          workers started without T3.11. The sentence names ``ticket_tree.py refresh --ticket <ID>``, and the rule
          moves no branch.
        - **A mergeable file does not lock** (``MergeableFiles``: ``pyproject.toml``, ``uv.lock``, ``mkdocs.yml``, a
          README, a graph, the parity page): the second ticket starts in its own worktree (``OwnHome``). It still waits
          while one of its prerequisites is committed on ``feature/tickets`` only, since a worktree of ``develop``
          would lack it.
        - **An area that names a mergeable file makes no area lock** (``locking_areas``): T9.16, T9.17, T9.39 and T9.51
          waited for each other on ``src/hscaffold/conf/app.yaml``. Its file is still judged by the file lock.
        - A ticket committed and not merged yet no longer locks its areas, but still locks the files of its plan.
        - A ticket whose ``ticket-run`` is live but not recorded yet (at its gate) locks its areas and the files of its
          plan as an open ticket does. **``problems`` is the one decision of ``check``, ``next``, ``resolve`` and
          ``watch``**: ``check`` once let T1.15 start while ``next`` held it back for a run at its gate (TKT-16).
        - **The areas of a ticket are those of the ticket graph and those of the packages that import a module of
          ``erp_models`` its plan changes** (``backend/models/importers.yaml``, D576): a change to one model reaches
          every package that imports it, so it locks their areas. A module the map does not list yet reaches none:
          the graph's areas cover it.
    """

    SAME_AREA: ClassVar[str] = "the same area"

    def __init__(
        self,
        graph_file: Optional[TicketGraphFile] = None,
        plans: Optional[TicketPlans] = None,
        done: Optional[DoneTickets] = None,
        gate: Optional[PhaseGate] = None,
        workflows: Optional[LiveWorkflows] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the start rule.

        Args:
            graph_file (Optional[TicketGraphFile]): Reads the ticket graph. Defaults to a new one.
            plans (Optional[TicketPlans]): Reads the plans. Defaults to new ones.
            done (Optional[DoneTickets]): The definition of done. Defaults to one on the ledger of ``plans``.
            gate (Optional[PhaseGate]): The gate of the phases. Defaults to a new one.
            workflows (Optional[LiveWorkflows]): Reads the live workflows. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.graph_file = graph_file if graph_file else TicketGraphFile()
        self.plans = plans if plans else TicketPlans()
        self.ledger: TicketLedger = self.plans.ledger
        self.done = done if done else DoneTickets(self.ledger)
        self.gate = gate if gate else PhaseGate()
        self.workflows = workflows if workflows else LiveWorkflows()
        self.model_areas = ModelImporterAreas()
        self.mergeable = MergeableFiles()
        self.missing = MissingPrerequisites(self.ledger.git, self.ledger.states)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _goes_first(self, ticket: str, other: str, starting: Set[str]) -> bool:
        """Return whether a ticket starting now goes before another one starting now: it comes first in roadmap order.

        Args:
            ticket (str): The ticket checked.
            other (str): The other ticket starting now.
            starting (Set[str]): The tickets whose run starts now.

        Returns:
            bool: Whether both start now and ``ticket`` comes before ``other`` by phase, then number.

        Notes:
            - **Two runs at their gate on one area do not both yield**: on 2027-01-01 T9.50 and T9.71 each refused
              itself for the other, and neither ran. The earlier one starts, and the later one waits for it.
        """
        return ticket in starting and other in starting and self.ledger.key(ticket) < self.ledger.key(other)

    ############################
    # Publicly Exposed Methods #
    ############################

    def areas_of(self, main: Path, tickets: Dict[str, JsonTypes.Object], ticket: str) -> Set[str]:
        """Return the areas a ticket changes: its areas in the graph, and those its plan's model files reach.

        Args:
            main (Path): The main checkout.
            tickets (Dict[str, JsonTypes.Object]): The tickets of the graph.
            ticket (str): The ticket ID.

        Returns:
            Set[str]: Its areas, ``*`` for every area.
        """
        self.logger.debug("Areas of: main %s, %d tickets.", main, len(tickets))
        areas = self.graph_file.area_of(tickets, ticket)
        if "*" in areas:
            return areas
        return areas | self.model_areas.areas_of(self.plans.plan_files(main, ticket), main)

    def shared_areas(self, mine: Set[str], theirs: Set[str]) -> List[str]:
        """Return the areas two tickets both change (``*`` overlaps every area, a folder the folders below it), sorted.

        Args:
            mine (Set[str]): The areas of one ticket.
            theirs (Set[str]): The areas of the other.

        Returns:
            List[str]: The shared areas.
        """
        self.logger.debug("Shared areas: %d against %d.", len(mine), len(theirs))
        if "*" in mine or "*" in theirs:
            return sorted(mine | theirs)
        shared = {
            max(one, other, key=len)
            for one in mine
            for other in theirs
            if one == other or one.startswith(other + "/") or other.startswith(one + "/")
        }
        return sorted(shared)

    def locking_areas(self, mine: Set[str], theirs: Set[str]) -> List[str]:
        """Return the shared areas that keep a ticket waiting: those that are not a mergeable file (TKT-16), sorted.

        Args:
            mine (Set[str]): The areas of one ticket.
            theirs (Set[str]): The areas of the other.

        Returns:
            List[str]: The areas of the area lock. ``*`` and a folder stay.
        """
        shared = self.shared_areas(mine, theirs)
        found = self.mergeable.locking(shared)
        self.logger.debug("Area lock on %d of %d shared areas.", len(found), len(shared))
        return found

    def covers(self, path: str, name: str) -> bool:
        """Tell whether ``path`` is the file ``name``, or a folder that holds it.

        Args:
            path (str): A file or a folder.
            name (str): A file.

        Returns:
            bool: True when ``path`` covers ``name``.
        """
        self.logger.debug("Covers: path %s, name %s.", path, name)
        folder = path.rstrip("/")
        return name.rstrip("/") == folder or name.startswith(folder + "/")

    def shared_files(self, mine: Set[str], theirs: Set[str]) -> List[str]:
        """Return the files two tickets both change (a folder overlaps the files under it), the narrower name, sorted.

        Args:
            mine (Set[str]): The files of one ticket.
            theirs (Set[str]): The files of the other.

        Returns:
            List[str]: The shared files.
        """
        return sorted(
            {b if self.covers(a, b) else a for a in mine for b in theirs if self.covers(a, b) or self.covers(b, a)}
        )

    def builds_on_merged(self, main: Path, ticket: str, finished: Optional[Set[str]] = None) -> bool:
        """Tell whether every prerequisite of a ticket is merged, so that a worktree of ``develop`` holds them all.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            finished (Optional[Set[str]]): The tickets of ``done_tickets()``, computed when not given.

        Returns:
            bool: True when the ticket may live in its own worktree.
        """
        deps = self.graph_file.deps_of(self.graph_file.graph(main), ticket)
        merged = set(self.done.done_tickets(main)) if finished is None and deps else finished or set()
        self.logger.debug("%s has %d prerequisites.", ticket, len(deps))
        return all(dep in merged for dep in deps)

    def locking_files(
        self, main: Path, ticket: str, shared: List[str], finished: Optional[Set[str]] = None
    ) -> List[str]:
        """Return the shared files that keep a ticket waiting (TKT-16).

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket that would start.
            shared (List[str]): The files it shares with another ticket.
            finished (Optional[Set[str]]): The tickets of ``done_tickets()``, computed when not given.

        Returns:
            List[str]: The files that are not mergeable, or every shared file while a prerequisite is not merged: the
            ticket then cannot have its own worktree.
        """
        self.logger.debug("Locking files of %s: %d shared.", ticket, len(shared))
        if not shared or len(self.mergeable.locking(shared)) == len(shared):
            return shared
        return self.mergeable.locking(shared) if self.builds_on_merged(main, ticket, finished) else shared

    def sharers(self, main: Path, ticket: str) -> Dict[str, str]:
        """Return the tickets that are not merged yet and change a file of this ticket's plan too.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.

        Returns:
            Dict[str, str]: The first shared file, by ticket.
        """
        ref = self.ledger.develop_ref(main)
        merged = self.ledger.merged_tickets(main, ref)
        others = (set(self.ledger.open_tickets(main)) | self.ledger.finished_tickets(main, ref)) - merged - {ticket}
        mine = self.plans.plan_files(main, ticket)
        shared = {other: self.shared_files(mine, self.plans.held_files(main, other)) for other in sorted(others)}
        self.logger.debug("%s is weighed against %d tickets.", ticket, len(others))
        return {other: names[0] for other, names in shared.items() if names}

    def file_problems(
        self, main: Path, ticket: str, holders: Dict[str, str], finished: Optional[Set[str]] = None
    ) -> List[str]:
        """Return, for each ticket of ``holders`` (with where it is), the files of ``ticket``'s plan it changes too.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket that would start.
            holders (Dict[str, str]): The other tickets that hold files, each with where it is.
            finished (Optional[Set[str]]): The tickets of ``done_tickets()``, computed when not given.

        Returns:
            List[str]: One sentence per ticket that holds a file of the plan.
        """
        self.logger.debug("File problems: main %s, ticket %s.", main, ticket)
        mine = self.plans.plan_files(main, ticket)
        found: List[str] = []
        for other, where in holders.items():
            shared = self.shared_files(mine, self.plans.held_files(main, other)) if mine and other != ticket else []
            shared = self.locking_files(main, ticket, shared, finished)
            if shared:
                found.append(f"{other} is {where} and changes {', '.join(shared)} too: wait for it (file lock).")
        return found

    def problems(
        self,
        main: Path,
        ticket: str,
        done: Optional[Set[str]] = None,
        merged: Optional[Set[str]] = None,
        finished: Optional[Set[str]] = None,
        starting: Optional[Set[str]] = None,
    ) -> List[str]:
        """Return why a ticket may not start yet (TKT-16, TKT-30), one sentence each.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            done (Optional[Set[str]]): The tickets merged or committed on ``feature/tickets``, computed when not given.
            merged (Optional[Set[str]]): The tickets merged only, computed when not given.
            finished (Optional[Set[str]]): The tickets of ``done_tickets()`` (TKT-23), computed when not given: a phase
                whose every ticket is in it is done, and a ticket of a later phase waits until that phase's
                harness-efficiency report is valid (TKT-30).
            starting (Optional[Set[str]]): The tickets whose ``ticket-run`` is live but not recorded as open yet, read
                from the workflows' journals when not given.

        Returns:
            List[str]: The problems, none when the ticket may start.
        """
        shared_branch = TicketHomes.SHARED_BRANCH
        tickets = self.graph_file.graph(main)
        if ticket not in tickets:
            return [f"{ticket} is not in the ticket graph: add it to {self.graph_file.GRAPH} first."]
        info = tickets[ticket]
        if done is None or merged is None:
            ref = self.ledger.develop_ref(main, fetch=done is None)
            merged = self.ledger.merged_tickets(main, ref) if merged is None else merged
            done = merged | self.ledger.finished_tickets(main, ref) if done is None else done
        found: List[str] = []
        finished = set(self.done.done_tickets(main)) if finished is None else finished
        deps = self.graph_file.deps_of(tickets, ticket)
        waiting = [dep for dep in deps if dep not in done | finished]
        if waiting:
            self.logger.debug("%s waits for %s.", ticket, ", ".join(waiting))
            found.append(
                f"{', '.join(waiting)} not done yet (merged, committed on {shared_branch}, or its issue closed): "
                f"{ticket} builds on {'it' if len(waiting) == 1 else 'them'}."
            )
        found.extend(self.missing.problems(main, ticket, deps, merged, self.ledger.develop_ref(main)))
        field = info.get("field")
        if isinstance(field, dict):
            found.append(
                f"{ticket} follows {field.get('after')}: it starts once that has happened ({field.get('start')})."
            )
        found.extend(self.gate.gate_problems(main, tickets.keys(), finished, ticket, self.ledger.develop_ref(main)))
        mine = self.areas_of(main, tickets, ticket)
        running = self.ledger.open_tickets(main)
        if ticket in running:
            return found
        for other, home in running.items():
            if other in done:
                continue
            shared = self.locking_areas(mine, self.areas_of(main, tickets, other))
            if shared:
                found.append(f"{other} is open in {home} and changes {', '.join(shared)}: wait for it (area lock).")
        holders = {other: f"open in {home}" for other, home in running.items() if other not in merged}
        for other in sorted(done - merged - set(holders), key=self.ledger.key):
            holders[other] = f"committed on {shared_branch}, not merged yet,"
        found.extend(self.file_problems(main, ticket, holders, finished))
        starting = self.workflows.starting_tickets(main, set(running)) if starting is None else starting
        found.extend(self.starting_overlaps(main, ticket, starting - done - set(running)))
        self.logger.debug("%s has %d problems with the start rule.", ticket, len(found))
        return found

    def live_run_problems(self, main: Path, ticket: str, from_gate: bool = False) -> List[str]:
        """Return why a ticket may not be started because a run of it is live (TKT-16, TKT-11).

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            from_gate (bool): Whether the gate of a run of the ticket asks.

        Returns:
            List[str]: One sentence when a run of it is live, else none.

        Notes:
            - Kept apart from ``problems``: ``--force`` never overrides it, and a milestone's rows do not show it.
        """
        runs = self.workflows.blocking_runs(main, ticket, from_gate)
        self.logger.debug("%s is held by %d live runs.", ticket, len(runs))
        if not runs:
            return []
        return [
            f"{ticket} has a live ticket-run ({', '.join(runs)}): wait for it, never start it twice. "
            "A run stopped by hand is recorded with progress.py stop --run <run id>."
        ]

    def overlap(self, main: Path, ticket: str, other: str) -> str:
        """Return what two tickets would both change: one area, or files of their plans.

        Args:
            main (Path): The main checkout.
            ticket (str): One ticket.
            other (str): The other.

        Returns:
            str: ``SAME_AREA``, the shared files followed by ``too``, or an empty string when they change nothing in
            common.
        """
        self.logger.debug("Overlap: main %s, ticket %s.", main, ticket)
        tickets = self.graph_file.graph(main)
        if self.locking_areas(self.areas_of(main, tickets, ticket), self.areas_of(main, tickets, other)):
            return self.SAME_AREA
        shared = self.shared_files(self.plans.plan_files(main, ticket), self.plans.plan_files(main, other))
        shared = self.locking_files(main, ticket, shared)
        return f"{', '.join(shared)} too" if shared else ""

    def starting_overlaps(self, main: Path, ticket: str, starting: Set[str]) -> List[str]:
        """Return why a ticket waits for a ticket that starts now and changes one of its areas or plan files.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            starting (Set[str]): The tickets whose run starts now: live at their gate, or offered before it by the
                same ``next``.

        Returns:
            List[str]: One sentence per such ticket.

        Notes:
            - When the ticket starts now too (its own run at its gate), only the one later in roadmap order waits
              (``_goes_first``); a ticket not starting waits for every one.
        """
        self.logger.debug("Starting overlaps: main %s, ticket %s.", main, ticket)
        found: List[str] = []
        for other in sorted(starting - {ticket}):
            if self._goes_first(ticket, other, starting):
                self.logger.debug("%s goes before %s, which also starts now.", ticket, other)
                continue
            what = self.overlap(main, ticket, other)
            if what:
                lock = "area lock" if what == self.SAME_AREA else "file lock"
                found.append(f"{other} starts now and changes {what}: wait for it ({lock}).")
        return found
