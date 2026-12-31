from __future__ import annotations

# Standard library imports
import argparse
import json
import re
from logging import Logger
from pathlib import Path
from typing import ClassVar, List, Optional, Pattern

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.reports.efficiency.collect.phase_collector import PhaseCollector
from bootstrap_harness.reports.efficiency.render.facts_renderer import FactsRenderer
from bootstrap_harness.reports.phases.phase_numbers import PhaseNumbers
from bootstrap_harness.reports.phases.phase_report_files import PhaseReportFiles
from bootstrap_harness.tickets.group.done_tickets import DoneTickets
from bootstrap_harness.tickets.start.ticket_graph_file import TicketGraphFile
from bootstrap_harness.tickets.tree.git.ticket_git import TicketGit


class EfficiencyCommand(HarnessCommand):
    """The command ``efficiency.py collect|check``: the facts of a finished phase and the check of its reports (TKT-30).

    Attributes:
        USAGE (str): The usage of the command, which ``--help`` prints.
        PHASE_ID (Pattern[str]): A phase as the command line writes it, ``P0``.
        collector (PhaseCollector): Gathers the facts of a phase.
        renderer (FactsRenderer): Writes the facts as Markdown tables.
        numbers (PhaseNumbers): The phases of the tickets.
        files (PhaseReportFiles): Where the reports are.
        graph_file (TicketGraphFile): The ticket graph.
        done (DoneTickets): The definition of done.
        git (TicketGit): Runs git.
        logger (Logger): Logger instance.

    Notes:
        ``collect`` prints the facts a harness-efficiency report is written from, as Markdown tables or JSON. ``check``
        prints one line per problem of each report present and, for every done phase, a missing report, and exits 1 when
        it prints anything. The text of ``--help`` is ``USAGE``.
        - A phase is **done** when all its tickets are (``DoneTickets``, TKT-23): a done phase needs its report, and
          the start rule holds the next phase until ``check`` passes.
        - ``collect`` never invents a fact (TKT-8): what the repository and GitHub do not hold is ``not known``.
    """

    USAGE: ClassVar[
        str
    ] = """Collect the facts of a finished phase, for its harness-efficiency report, and check the reports (TKT-30).

Usage, from the repository root:
    python3 .claude/scripts/reports/efficiency.py collect --phase P0 [--json] [--offline]
    python3 .claude/scripts/reports/efficiency.py check [--phase P0]

``collect`` reads, for every ticket of the phase in the ticket graph, only what the repository holds:
``docs/tickets/<ID>/PROGRESS.md`` (the timings block written by ``progress.py timings``: overall time, agent time,
time between runs, runs, tokens by model, every run's phases and steps; the events: plans, approvals, waves, blocked
files, verify rounds and stops, review rounds and blocking findings, decisions of the person; the follow-ups),
``REVIEW.md`` (verdict, assumptions accepted, follow-ups), ``PLAN.md`` (tasks, waves, agents), ``tests-evidences/``,
the ticket graph (dependencies, size estimates) and the first-parent history of ``origin/develop``: the merge that
brought each ticket, and the harness, CI and fix merges of the phase's window (the gaps found while it ran) and after
it. With ``gh`` and a login (not ``--offline``), it adds each pull request's open-to-merge time and, for the tickets'
pull requests, the check runs of every pushed commit; without them, those facts are "not known" (TKT-24). It prints
the facts as Markdown tables, or as JSON with ``--json``: the report is written from them, never from memory (TKT-8).
It also reads what ``progress.py`` records besides the timings: the person's code review (``Code review started`` and
``ended`` events, TKT-18), the context of each step's first call (the fixed context every step loads), and the
coordinator's work of ``docs/tickets/HARNESS-WORK-P<n>.md`` (``progress.py coordinator --phase P<n> --write``); and,
with ``gh``, whether a pull request was left to a person (its ``needs-person`` label, TKT-15).

Its Queues section (TKT-30) gives, per ticket, the timed runs of its code checks (``check-times.json``) with their
slot waits and time by check, the hand-back hooks that gave up on a slot, the time from the plan's approval to the
first build run and what the start rule held it for; and, from the records of this machine, the API throttle's waits and
the give-ups of hooks of no ticket.

``check`` prints one line per problem of each report present (a section missing or out of order, no lever, a lever
with no priority, a placeholder left, from P10 no ``### 🚦 Queues`` heading) and, for every **done** phase (all its
tickets done, ``done_tickets()``, TKT-23), a missing report. It exits 1 when it prints anything.

Times read from ``PROGRESS.md`` are the local times of the machine that wrote them; git dates are converted to this
machine's local time. Token figures are summed from the rounded values of ``PROGRESS.md`` (k: thousand, M: million).
"""
    PHASE_ID: ClassVar[Pattern[str]] = re.compile(r"^P(\d+)$")

    def __init__(
        self,
        collector: Optional[PhaseCollector] = None,
        renderer: Optional[FactsRenderer] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            collector (Optional[PhaseCollector]): Gathers the facts of a phase. Defaults to a new one.
            renderer (Optional[FactsRenderer]): Writes the facts as Markdown tables. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger)
        self.collector = collector if collector else PhaseCollector()
        self.renderer = renderer if renderer else FactsRenderer()
        self.numbers = PhaseNumbers()
        self.files = PhaseReportFiles()
        self.graph_file = TicketGraphFile()
        self.done = DoneTickets()
        self.git = TicketGit()

    ############################
    # Internal Helpers Methods #
    ############################

    def _phase_number(self, text: str) -> int:
        """Return the number of a phase written ``P<n>``.

        Args:
            text (str): The phase, as the command line writes it.

        Returns:
            int: The phase's number.

        Raises:
            SystemExit: When the text is not a phase.
        """
        match = self.PHASE_ID.match(text)
        if not match:
            self.logger.error("The phase is not written as P0, P1 ...")
            raise SystemExit(f"Unknown phase {text}: use P0, P1 ...")
        return int(match.group(1))

    def _check(self, root: Path, only: Optional[int]) -> List[str]:
        """Return the problems of each report present and the missing report of each done phase (TKT-30).

        Args:
            root (Path): The checkout.
            only (Optional[int]): The one phase to check, or None for every phase.

        Returns:
            List[str]: The problems, one line each.
        """
        self.logger.debug(
            "Returning the problems of each report present and the missing report of each done phase (TKT-30)."
        )
        tickets = self.graph_file.graph(root)
        done = set(self.done.done_tickets(root))
        wanted = sorted(set(self.files.present_reports(root)) | set(self.numbers.done_phases(tickets.keys(), done)))
        found: List[str] = []
        for number in wanted:
            if only is None or number == only:
                found.extend(self.files.file_problems(root, number))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Parse the command line and run ``collect`` or ``check``.

        Args:
            argv (List[str]): The arguments, without the program name.

        Returns:
            int: 0, or 1 when ``check`` finds a problem.
        """
        self.logger.debug("Parsing the command line and run ``collect`` or ``check``.")
        parser = argparse.ArgumentParser(
            description=self.USAGE.splitlines()[0],
            epilog=self.USAGE,
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        sub = parser.add_subparsers(dest="command", required=True)
        gather = sub.add_parser("collect")
        gather.add_argument("--phase", required=True)
        gather.add_argument("--json", action="store_true")
        gather.add_argument("--offline", action="store_true")
        sub.add_parser("check").add_argument("--phase")
        args = parser.parse_args(argv)
        top = Path(self.git.command(Path.cwd(), "rev-parse", "--show-toplevel")[1])
        if args.command == "collect":
            facts = self.collector.collect(top, self._phase_number(args.phase), offline=args.offline)
            print(
                json.dumps(facts, ensure_ascii=False, indent=2, default=str)
                if args.json
                else self.renderer.render(facts)
            )
            return 0
        found = self._check(top, self._phase_number(args.phase) if args.phase else None)
        for problem in found:
            print(problem)
        return 1 if found else 0
