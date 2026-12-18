from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.tickets.group.models.exceptions import SETicketGroupError
from bootstrap_harness.tickets.group.models.group_row import GroupRow
from bootstrap_harness.tickets.group.start_choice import StartChoice
from bootstrap_harness.tickets.start.live_workflows import LiveWorkflows
from bootstrap_harness.tickets.start.start_rule import StartRule


class TicketGroups:
    """A group of tickets (TKT-20): the tickets under issues, epics and phases, their order and their state.

    Attributes:
        TICKET_ID (re.Pattern[str]): A ticket ID, such as ``T0.10``.
        EPIC_ID (re.Pattern[str]): An epic ID, such as ``E0.4``.
        PHASE_ID (re.Pattern[str]): A phase ID, such as ``P1``.
        ISSUE_REF (re.Pattern[str]): An issue number, such as ``#12``.
        rule (StartRule): The start rule, with the graph, the ledger, the plans and the definition of done.
        workflows (LiveWorkflows): Reads the workflows running now.
        choice (StartChoice): Chooses the largest set of tickets that start together.
        notes (List[str]): The notes for the person, in the order they arise: the command prints them on stderr.
        logger (Logger): Logger instance.

    Notes:
        A reference is an issue number (``#12``: a ticket, or an epic or a phase with every ticket under it, through
        the sub-issues of ``.claude/github.json``), a ticket ID, an epic ID or a phase ID. Done tickets are left out;
        the rest are ordered by their prerequisites.

        **``rows`` is the one answer of ``resolve``, ``next`` and ``watch``**: a ticket may start when the start rule
        (``StartRule.problems``, the same as ``check``) finds nothing and it belongs to the largest set of such tickets
        that change no area and no plan file in common (``StartChoice``). ``watch`` once printed ``CAN START`` for two
        tickets of one area where ``next`` returned one (TKT-16, TKT-20).
    """

    TICKET_ID: ClassVar[re.Pattern[str]] = re.compile(r"^T\d+\.\d{2}$")
    EPIC_ID: ClassVar[re.Pattern[str]] = re.compile(r"^E\d+\.\d+$")
    PHASE_ID: ClassVar[re.Pattern[str]] = re.compile(r"^P\d+$")
    ISSUE_REF: ClassVar[re.Pattern[str]] = re.compile(r"^#(\d+)$")

    def __init__(
        self,
        rule: Optional[StartRule] = None,
        workflows: Optional[LiveWorkflows] = None,
        notes: Optional[List[str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the groups.

        Args:
            rule (Optional[StartRule]): The start rule. Defaults to a new one.
            workflows (Optional[LiveWorkflows]): Reads the workflows. Defaults to the start rule's.
            notes (Optional[List[str]]): The notes for the person, shared with the command. Defaults to a new list.
            logger (Optional[Logger]): Logger instance.
        """
        self.rule = rule if rule else StartRule()
        self.workflows = workflows if workflows else self.rule.workflows
        self.choice = StartChoice()
        self.notes = notes if notes is not None else []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _identities(self, main: Path, refs: List[str]) -> Tuple[List[str], Dict[str, List[str]]]:
        """Return the ticket, epic or phase ID each reference names, and the sub-issues of each issue.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.

        Returns:
            Tuple[List[str], Dict[str, List[str]]]: The IDs, in the order of the references, and the sub-issues.

        Raises:
            SETicketGroupError: When a reference is unknown.
        """
        state = self.rule.done.github_state(main)
        issues = state.get("issues", {})
        known = issues.items() if isinstance(issues, dict) else []
        by_number = {int(str(v["number"])): k for k, v in known if isinstance(v, dict) and "number" in v}
        children: Dict[str, List[str]] = {}
        links = state.get("subissues", [])
        for parent, child in (
            [tuple(pair) for pair in links if isinstance(pair, list)] if isinstance(links, list) else []
        ):
            children.setdefault(str(parent), []).append(str(child))
        idents: List[str] = []
        for ref in refs:
            issue = self.ISSUE_REF.match(ref)
            ident = by_number.get(int(issue.group(1))) if issue else ref
            if ident is None or not (
                self.TICKET_ID.match(ident) or self.EPIC_ID.match(ident) or self.PHASE_ID.match(ident)
            ):
                self.logger.error("Unknown reference %s.", ref)
                raise SETicketGroupError(f"Unknown reference {ref}: use #<issue>, T0.10, E0.4 or P1.")
            idents.append(ident)
        return idents, children

    def _held_back(self, main: Path, free: List[str]) -> Dict[str, List[str]]:
        """Return why each ticket the start rule lets start is held back by a ticket that starts with it.

        Args:
            main (Path): The main checkout.
            free (List[str]): The approved tickets the start rule lets start, in roadmap order.

        Returns:
            Dict[str, List[str]]: For each of them, the reasons it waits: none for the tickets that start now, the
            first of them that changes one of its areas or plan files for the others.
        """
        overlaps: Dict[Tuple[str, str], str] = {}
        for index, ticket in enumerate(free):
            for other in free[index + 1 :]:
                what = self.rule.overlap(main, ticket, other)
                if what:
                    overlaps[(ticket, other)] = overlaps[(other, ticket)] = what
        conflicts: Dict[str, Set[str]] = {}
        for ticket, other in overlaps:
            conflicts.setdefault(ticket, set()).add(other)
        chosen = self.choice.largest(free, conflicts)
        held: Dict[str, List[str]] = {}
        for ticket in free:
            other = next((c for c in chosen if (ticket, c) in overlaps), None)
            held[ticket] = self.rule.starting_overlaps(main, ticket, {other}) if other else []
            if other:
                self.notes.append(
                    f"note: {ticket} waits for {other}, which starts now and changes {overlaps[(ticket, other)]}."
                )
        self.logger.debug("%d of %d free tickets start now.", len(chosen), len(free))
        return held

    ############################
    # Publicly Exposed Methods #
    ############################

    def expand(self, ident: str, children: Dict[str, List[str]]) -> List[str]:
        """Return the tickets under an issue, through its sub-issues, down to the tickets.

        Args:
            ident (str): A ticket, epic or phase ID.
            children (Dict[str, List[str]]): The sub-issues of each issue.

        Returns:
            List[str]: The ticket IDs, the ticket itself for a ticket.
        """
        self.logger.debug("Expand: ident %s, %d children.", ident, len(children))
        if self.TICKET_ID.match(ident):
            return [ident]
        found: List[str] = []
        for child in children.get(ident, []):
            found.extend(self.expand(child, children))
        return found

    def members(self, main: Path, refs: List[str]) -> List[str]:
        """Return every ticket of a group, done ones included, in the order the references name them.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.

        Returns:
            List[str]: The ticket IDs, each once.

        Raises:
            SETicketGroupError: When a reference is unknown or holds no ticket.
        """
        idents, children = self._identities(main, refs)
        wanted: List[str] = []
        for ref, ident in zip(refs, idents, strict=True):
            found = self.expand(ident, children)
            if not found:
                self.logger.error("%s holds no ticket.", ref)
                raise SETicketGroupError(
                    f"{ref} ({ident}) holds no ticket: run python3 .claude/scripts/github/board.py bootstrap first."
                )
            wanted.extend(ticket for ticket in found if ticket not in wanted)
        return wanted

    def off_board(self, main: Path, refs: List[str]) -> List[str]:
        """Return the tickets of the roadmap's phases a group names that the board does not hold under them.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.

        Returns:
            List[str]: The ticket IDs of the ticket graph, in the order of their ID, left out of ``members``.

        Raises:
            SETicketGroupError: When a reference is unknown or holds no ticket.

        Notes:
            A ticket added to the ticket graph after ``board.py bootstrap`` has no issue under its phase in
            ``.claude/github.json``, so no group holds it: P1 counted 44 tickets while the roadmap held 45 (T1.45). The
            progress report names these tickets, so that its count is not taken for the roadmap's.
        """
        held = set(self.members(main, refs))
        phases = {f"T{ident[1:]}." for ident in self._identities(main, refs)[0] if self.PHASE_ID.match(ident)}
        found = [t for t in self.rule.graph_file.graph(main) if t[: t.index(".") + 1] in phases and t not in held]
        self.logger.debug("%d tickets of the roadmap are not on the board under %s.", len(found), " ".join(refs))
        return sorted(found, key=self.rule.ledger.key)

    def resolve(self, main: Path, refs: List[str]) -> List[str]:
        """Return the tickets of a group, done ones left out, every prerequisite before the tickets that need it.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group.

        Returns:
            List[str]: The ticket IDs, in order.

        Raises:
            SETicketGroupError: When a reference is unknown or holds no ticket.
        """
        self.logger.debug("Resolve: main %s, %d refs.", main, len(refs))
        wanted = self.members(main, refs)
        tickets = self.rule.graph_file.graph(main)
        done = self.rule.done.done_tickets(main)
        left = sorted((ticket for ticket in wanted if ticket not in done), key=self.rule.ledger.key)
        ordered: List[str] = []
        while left:
            ready = [t for t in left if not any(d in left for d in self.rule.graph_file.deps_of(tickets, t))]
            step = ready[0] if ready else left[0]
            ordered.append(step)
            left.remove(step)
        return ordered

    def rows(self, main: Path, group: List[str]) -> List[GroupRow]:
        """Return the state of every ticket of a group.

        Args:
            main (Path): The main checkout.
            group (List[str]): The tickets of the group.

        Returns:
            List[GroupRow]: One row per ticket, in order.

        Notes:
            - **The tickets that may start are the largest set of approved ones that the start rule lets start and
              that change nothing in common** (``StartChoice``), the earliest in roadmap order among sets of one size:
              ``next`` once took them greedily, and one ticket that changed many shared files held back several that
              could all have run (L-115).
            - A ticket held back only by a ticket of that set gets a note for the person, naming the first such ticket
              of the group: the two cannot start together, and once that one runs, ``check`` refuses this one as well.
        """
        rule, ledger = self.rule, self.rule.ledger
        ref = ledger.develop_ref(main, fetch=True)
        merged = ledger.merged_tickets(main, ref)
        finished = ledger.finished_tickets(main, ref)
        done = merged | finished
        running = ledger.open_tickets(main)
        planning = self.workflows.planning_tickets(main)
        starting = self.workflows.starting_tickets(main, set(running))
        tickets = rule.graph_file.graph(main)
        all_done = set(rule.done.done_tickets(main))
        states: Dict[str, str] = {}
        blockers: Dict[str, List[str]] = {}
        for ticket in group:
            if ticket in merged:
                state = "merged"
            elif ticket in finished:
                state = "review"
            elif ticket in running:
                state = "code_review" if rule.plans.plan_state(main, ticket) == "code_review" else "running"
            elif ticket in starting:
                state = "running"
            else:
                state = rule.plans.plan_state(main, ticket)
                if state in ("no_plan", "planned") and ticket in planning:
                    state = "planning"
            states[ticket] = state
            blockers[ticket] = (
                rule.problems(main, ticket, done, merged, all_done, starting) if state == "approved" else []
            )
        free = [ticket for ticket in group if states[ticket] == "approved" and not blockers[ticket]]
        blockers.update(self._held_back(main, free))
        found = [
            GroupRow(
                ticket=ticket,
                state=states[ticket],
                title=rule.plans.title_of(main, ticket),
                waits_for=[d for d in rule.graph_file.deps_of(tickets, ticket) if d not in done],
                can_start=states[ticket] == "approved" and not blockers[ticket],
                problems=blockers[ticket],
            )
            for ticket in group
        ]
        self.logger.debug("Read the state of %d tickets.", len(found))
        return found
