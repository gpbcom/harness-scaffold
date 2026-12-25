from __future__ import annotations

# Standard library imports
import os
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.models.report.group_facts import GroupFacts
from bootstrap_harness.reports.progress.report.progress_bars import ProgressBars
from bootstrap_harness.tickets.group.group_report import GroupReport
from bootstrap_harness.tickets.group.models.group_row import GroupRow
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups


class MilestoneSection:
    """The 🧭 Milestone and ✋ Waiting tickets sections of the progress report (TKT-9, TKT-20).

    Attributes:
        USAGE_ENV (str): The variable naming the file that caches the weekly usage of the Claude account.
        COUNTED (Tuple[str, ...]): The states counted on the 📊 line, in their order.
        ACTIVE (Tuple[str, ...]): The states listed one line each in the milestone: every state but approved
            (listed in Waiting tickets) and merged.
        MOVING (Tuple[str, ...]): The states that keep a watch going.
        SHOWN (int): The most files or areas a start-rule reason shows before ``… and N more``.
        LISTED (re.Pattern[str]): A start-rule reason that names the ticket holding another, what both change and the
            lock.
        BOARD (str): The command that puts the roadmap's tickets on the board.
        STOPPED_ICON (str): The icon of an open ticket whose run is not live.
        STOPPED_LABEL (str): The label of an open ticket whose run is not live.
        PULL_REQUEST_NUMBER (re.Pattern[str]): The start of a pull request text that carries a number.
        groups (TicketGroups): The groups and the state of their tickets.
        group_report (GroupReport): The icons and labels of the states, and the pull request of a finished ticket.
        bars (ProgressBars): The bars and the plan tasks.
        logger (Logger): Logger instance.

    Notes:
        - The facts come from ``TicketGroups.rows``, the one answer of ``resolve``, ``next`` and ``watch``: the
          ``▶️ CAN START <ID>`` lines are those ``next`` prints, and ``/issue-run`` starts a run on each.
        - **The usage line is read from a file, never from the account**: the harness reads no credential. The
          session that wants it writes ``HH:MM week <pct> resets <iso> | ...`` in a file and names it in
          ``HS_USAGE_CACHE``; without it the line is left out.
        - **A start-rule reason is shortened here, never in the start rule**: ``tickets.py check`` still prints every
          file, but the report gives one line per holding ticket, the first ``SHOWN`` files of each lock and how many
          more, and leaves the main checkout out. T1.42 changes 485 files, and one Waiting tickets line of T1.44 grew
          to 35 KB, more than a Monitor event shows.
        - **An open ticket is shown as running only while a run of it is live**: ``LiveWorkflows.live_tickets`` is read
          once per milestone, and a ``running`` ticket outside it is written ``⏹️ stopped`` (REQ-T06-13). A run is
          live by the one rule of ``LiveWorkflows.stalled``, the 👥 Live runs section's: a run inside a long tool call
          is never written stopped.
        - **The 📊 line counts such a ticket ``⏹️ stopped``, never ``🔄 running``**, as its own line shows it: a run
          stopped by hand (``progress.py stop``) left T9.13 at ``🔄 running 1`` beside its ``⏹️`` line (L-191).
        - **A pull request is shown only with its number**: ``gh`` answers ``null null`` for a branch without one,
          which would read ``#null``.
    """

    USAGE_ENV: ClassVar[str] = "HS_USAGE_CACHE"
    COUNTED: ClassVar[Tuple[str, ...]] = (
        "running",
        "code_review",
        "review",
        "approved",
        "planned",
        "planning",
        "no_plan",
    )
    ACTIVE: ClassVar[Tuple[str, ...]] = ("running", "code_review", "review", "planned", "planning", "no_plan")
    MOVING: ClassVar[Tuple[str, ...]] = ("running", "review", "planning")
    SHOWN: ClassVar[int] = 3
    LISTED: ClassVar[re.Pattern[str]] = re.compile(
        r"^(?P<holder>\S+) (?P<state>.+?) and changes (?P<items>.+?)(?: too)?"
        r": wait for it \((?P<lock>area|file) lock\)\.$"
    )
    BOARD: ClassVar[str] = "python3 .claude/scripts/github/board.py bootstrap"
    STOPPED_ICON: ClassVar[str] = "⏹️"
    STOPPED_LABEL: ClassVar[str] = "stopped: open, but no run of it is live"
    PULL_REQUEST_NUMBER: ClassVar[re.Pattern[str]] = re.compile(r"^ · #\d+ ")

    def __init__(
        self,
        groups: Optional[TicketGroups] = None,
        group_report: Optional[GroupReport] = None,
        bars: Optional[ProgressBars] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the section.

        Args:
            groups (Optional[TicketGroups]): The groups. Defaults to new ones.
            group_report (Optional[GroupReport]): The icons, labels and pull requests. Defaults to one on ``groups``.
            bars (Optional[ProgressBars]): The bars. Defaults to new ones.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.groups = groups if groups else TicketGroups(logger=self.logger)
        self.group_report = group_report if group_report else GroupReport(self.groups, self.logger)
        self.bars = bars if bars else ProgressBars(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _listed(self, items: List[str]) -> str:
        """Return the first ``SHOWN`` items joined, followed by how many more there are.

        Args:
            items (List[str]): The items to list.

        Returns:
            str: The first items joined, followed by how many more there are.
        """
        self.logger.debug("Returning the first ``SHOWN`` items joined, followed by how many more there are.")
        more = len(items) - self.SHOWN
        return ", ".join(items[: self.SHOWN]) + (f" … and {more} more" if more > 0 else "")

    def _reasons(self, main: Path, problems: List[str]) -> List[str]:
        """Return the start-rule reasons of a ticket, short enough for the report: one line per ticket that holds it.

        Args:
            main (Path): The main checkout.
            problems (List[str]): The reasons, as ``StartRule.problems`` gives them.

        Returns:
            List[str]: Such as ``✋ T1.42 is open: wait for it · area lock on backend/models · file lock on uv.lock``:
            each holder with its locks, each lock with its first ``SHOWN`` files or areas, the main checkout left out
            and any other path relative to it. A reason of another shape is kept, one line.
        """
        self.logger.debug("Returning the start-rule reasons of a ticket.")
        held: Dict[str, List[str]] = {}
        for problem in problems:
            text = re.sub(r" in " + re.escape(str(main)) + r"(?![\w.-])", "", problem).replace(f"{main.parent}/", "../")
            found = self.LISTED.match(text)
            if not found:
                held.setdefault(text, [])
                continue
            head = f"{found.group('holder')} {found.group('state').rstrip(',')}: wait for it"
            items = self._listed(found.group("items").split(", "))
            held.setdefault(head, []).append(f"{found.group('lock')} lock on {items}")
        return [f"✋ {' · '.join([head, *locks])}" for head, locks in held.items()]

    def _detail(
        self,
        main: Path,
        row: GroupRow,
        areas: Dict[str, JsonTypes.Object],
        live: Optional[Set[str]] = None,
    ) -> List[str]:
        """Return the lines of one ticket.

        Args:
            main (Path): The main checkout.
            row (GroupRow): The ticket and its state.
            areas (Dict[str, JsonTypes.Object]): The ticket graph.
            live (Optional[Set[str]]): The tickets of a live run. Defaults to none, which no approved row needs.

        Returns:
            List[str]: Its line (its state, its tasks and files, its pull request, what it waits for, its areas), then
            one nested ``✋`` line per ticket that holds it (``_reasons``), but the prerequisites ``⛓️`` already names.
        """
        self.logger.debug("Returning the lines of one ticket.")
        rule = self.groups.rule
        detail = GroupReport.LABEL[row.state]
        icon = GroupReport.ICON[row.state]
        if row.state == "running" and live is not None and row.ticket not in live:
            self.logger.debug("%s is open but no run of it is live.", row.ticket)
            icon, detail = self.STOPPED_ICON, self.STOPPED_LABEL
        if row.state in ("running", "code_review"):
            states = rule.ledger.states
            loaded = states.load_state(main, row.ticket)
            plan_ids = self.bars.plan_task_ids(rule.ledger.folder_of(main, row.ticket) / "PLAN.md")
            current = states.current_ids(main, row.ticket, loaded)
            done = len([task for task in plan_ids if task in current])
            owned = len(states.ticket_paths(loaded, row.ticket))
            detail += f" · 🧩 {done}/{len(plan_ids) or '?'} tasks · 📄 {owned} files"
        if row.state == "review":
            request = self.group_report.pull_request_line(main, row.ticket)
            if self.PULL_REQUEST_NUMBER.match(request):
                detail += request
        if row.waits_for:
            detail += f" · ⛓️ waits for {', '.join(row.waits_for)}"
        if row.can_start:
            detail += " · ▶️ may start"
        area = ", ".join(sorted(rule.graph_file.area_of(areas, row.ticket)))  # type: ignore
        line = f"- {icon} {row.ticket}  {row.title[:60]} · {detail}" + (f" · 🗂️ {area}" if area else "")
        named = f"{', '.join(row.waits_for)} not done yet " if row.waits_for else None
        reasons = [problem for problem in row.problems if not (named and problem.startswith(named))]
        return [line, *[f"  - {reason}" for reason in self._reasons(main, reasons)]]

    ############################
    # Publicly Exposed Methods #
    ############################

    def facts(self, main: Path, refs: List[str]) -> GroupFacts:
        """Return the tickets of a milestone and their state.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the group (``P1``, ``E1.2``, ``T1.40``, ``#12``).

        Returns:
            GroupFacts: Every ticket counted, the ones not done with their state, what may start, and whether the
            group ended.

        Raises:
            SETicketGroupError: When a reference is unknown or holds no ticket.
        """
        total = len(self.groups.members(main, refs))
        off_board = tuple(self.groups.off_board(main, refs))
        rows = self.groups.rows(main, self.groups.resolve(main, refs))
        startable = tuple(row.ticket for row in rows if row.can_start)
        finished = all(row.state == "merged" for row in rows)
        moving = any(row.state in self.MOVING for row in rows) or bool(startable)
        self.logger.debug("Read the milestone %s: %d tickets, %d not done.", " ".join(refs), total, len(rows))
        return GroupFacts(tuple(refs), total, tuple(rows), startable, finished or not moving, off_board)

    def usage_line(self) -> str:
        """Return the weekly usage of the Claude account, from the file ``HS_USAGE_CACHE`` names.

        Returns:
            str: Such as ``📊 weekly usage: 72% (read at 10:58, resets 2026-12-04T09:00)``, a ⚠️ line when the file
            cannot be read, or an empty string when the variable is not set.
        """
        name = os.environ.get(self.USAGE_ENV, "").strip()
        if not name:
            return ""
        try:
            fields = Path(name).read_text(encoding="utf-8").split("|", 1)[0].split()
        except OSError:
            self.logger.warning("The usage cache %s cannot be read.", name)
            return f"⚠️ weekly usage: {name} cannot be read."
        if len(fields) < 5 or fields[1] != "week" or fields[3] != "resets":
            self.logger.warning("The usage cache %s holds no usage line.", name)
            return f"⚠️ weekly usage: {name} holds no line HH:MM week <pct> resets <time>."
        return f"📊 weekly usage: {fields[2].rstrip('%')}% (read at {fields[0]}, resets {fields[4]})"

    def milestone_lines(self, main: Path, facts: GroupFacts) -> List[str]:
        """Return the 🧭 Milestone section: the bar, the counts, each active ticket, what may start, the usage.

        Args:
            main (Path): The main checkout.
            facts (GroupFacts): The milestone's tickets.

        Returns:
            List[str]: The lines of the section.
        """
        self.logger.debug(
            "Returning the 🧭 Milestone section: the bar, the counts, each active ticket, what may start, the usage."
        )
        rows = list(facts.rows)
        areas = self.groups.rule.graph_file.graph(main)
        live = self.groups.workflows.live_tickets(main, "ticket-run")
        stopped = {row.ticket for row in rows if row.state == "running" and row.ticket not in live}
        parts: List[str] = []
        for name in self.COUNTED:
            number = sum(1 for row in rows if row.state == name and row.ticket not in stopped)
            parts.append(f"{GroupReport.ICON[name]} {GroupReport.LABEL[name]} {number}")
            if name == "running" and stopped:
                parts.append(f"{self.STOPPED_ICON} stopped {len(stopped)}")
        counts = " · ".join(parts)
        lines = [
            f"🏁 Milestone {self.bars.bar(facts.done, facts.total)} · {facts.done}/{facts.total} tickets done"
            f" · ⏳ {facts.total - facts.done} left",
            f"📊 {counts}",
        ]
        if facts.off_board:
            one = len(facts.off_board) == 1
            lines.insert(
                1,
                f"🗺️ {self._listed(list(facts.off_board))} {'is' if one else 'are'} in the roadmap but not under "
                f"{' '.join(facts.refs)} on the board, so not counted: {self.BOARD} adds {'it' if one else 'them'}.",
            )
        lines += [
            line
            for state in self.ACTIVE
            for row in rows
            if row.state == state
            for line in self._detail(main, row, areas, live)  # type: ignore
        ]
        lines += [f"▶️ CAN START {ticket}" for ticket in facts.startable] or ["▶️ nothing may start now"]
        usage = self.usage_line()
        if usage:
            lines.append(usage)
        if all(row.state == "merged" for row in rows):
            lines.append("🏁 Every ticket of the group is merged.")
        elif facts.ended:
            waiting = [f"{row.ticket} ({GroupReport.LABEL[row.state]})" for row in rows if row.state != "merged"]
            lines.append(f"✋ Waiting for the person: {', '.join(waiting)}")
        return lines

    def waiting_lines(self, main: Path, facts: GroupFacts) -> List[str]:
        """Return the ✋ Waiting tickets section: every approved ticket, with what it waits for.

        Args:
            main (Path): The main checkout.
            facts (GroupFacts): The milestone's tickets.

        Returns:
            List[str]: The lines of each approved ticket, or one line saying there is none.
        """
        self.logger.debug("Returning the ✋ Waiting tickets section: every approved ticket, with what it waits for.")
        areas = self.groups.rule.graph_file.graph(main)
        approved = [row for row in facts.rows if row.state == "approved"]
        return [line for row in approved for line in self._detail(main, row, areas)] or [  # type: ignore
            "💤 no approved ticket is waiting"
        ]
