from __future__ import annotations

# Standard library imports
import time
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from bootstrap_harness.reports.progress.live.run_reader import RunReader
from bootstrap_harness.reports.progress.models.report.group_facts import GroupFacts
from bootstrap_harness.reports.progress.models.report.live_run import LiveRun
from bootstrap_harness.reports.progress.models.report.progress_snapshot import ProgressSnapshot
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths
from bootstrap_harness.reports.progress.report.progress_bars import ProgressBars
from bootstrap_harness.reports.progress.report.report_commands import ReportCommands
from bootstrap_harness.reports.progress.report.report_guard import ReportGuard
from bootstrap_harness.reports.progress.report.sections.machine_section import MachineSection
from bootstrap_harness.reports.progress.report.sections.milestone_section import MilestoneSection
from bootstrap_harness.reports.progress.report.sections.running_for_section import RunningForSection
from bootstrap_harness.reports.progress.report.sections.runs_section import RunsSection
from bootstrap_harness.reports.progress.report.sections.worktrees_section import WorktreesSection
from bootstrap_harness.reports.progress.timings.timings_report import TimingsReport
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader
from bootstrap_harness.throttle.throttle_report import ThrottleReport
from bootstrap_harness.tickets.group.group_report import GroupReport
from bootstrap_harness.tickets.group.ticket_groups import TicketGroups


class ProgressReport:
    """The 2-minute progress report, one template for ``tickets.py watch`` and ``progress.py watch`` (TKT-9).

    Attributes:
        SECTIONS (Tuple[str, ...]): The heading of each section, in order.
        KEPT_STARTS (Tuple[str, ...]): The starts of a line printed as it is: a list item, a table row, a heading.
        LINE_MAX (int): The most characters of one line of a section, ``…`` included.
        FACTS_TIMEOUT_S (int): The seconds the milestone's facts may take (git, the ticket graph, GitHub).
        SECTION_TIMEOUT_S (int): The seconds any other section may take.
        THROTTLE_TIMEOUT_S (int): The seconds the lines of the API throttle may take.
        groups (TicketGroups): The groups and the state of their tickets.
        guard (ReportGuard): Turns a source's failure into one ⚠️ line.
        reader (RunReader): Reads a run.
        milestone (MilestoneSection): Sections 1 and 2.
        runs (RunsSection): Section 3.
        throttle (ThrottleReport): The API throttle's lines, at the top of section 3.
        worktrees (WorktreesSection): Section 4.
        machine (MachineSection): Section 5.
        running_for (RunningForSection): Section 6.
        logger (Logger): Logger instance.

    Notes:
        The report is one Markdown block, its sections always in this order:

        1. ``## 🧭 Milestone``: the 🏁 bar of the tickets done, the counts by state, each ticket not approved nor done,
           the ``▶️ CAN START <ID>`` lines and the 📊 weekly usage when ``HS_USAGE_CACHE`` names its file;
        2. ``## ✋ Waiting tickets``: every approved ticket, with what it waits for;
        3. ``## 👥 Live runs``: the 🚦 API throttle and each agent that waits for it (TKT-35), then each live run,
           its 📶 steps and 🧩 tasks bars, a table of every agent and its tokens by model;
        4. ``## 🌿 Worktrees, background branches and pull requests``;
        5. ``## 🖥️ Machine``: CPU and load, memory, swap, processes, containers, disks;
        6. ``## ⏱️ Running for``: each running ticket's first run, runs and time worked.
        - **The owner asked for this report again and again, from 2026-11-27 to 2026-12-01**: exhaustive, colourised,
          with icons, well organised, never summarised; the session improvised it in a shell script each time. The
          harness prints it now, so the session only relays it, whole.
        - **Every section degrades on its own**: a source that fails or does not answer in time prints one ⚠️ line in
          its section, and the other sections still print (``ReportGuard``).
        - It is printed as one block, so that one Monitor event holds the whole report, and every line of a section is
          a list item or a table row, so that Markdown never runs two lines into one.
        - **No line is longer than ``LINE_MAX``**: a Monitor event cuts a long output, and one 35 KB line once hid
          every section after it.
    """

    SECTIONS: ClassVar[Tuple[str, ...]] = (
        "## 🧭 Milestone",
        "## ✋ Waiting tickets",
        "## 👥 Live runs",
        "## 🌿 Worktrees, background branches and pull requests",
        "## 🖥️ Machine",
        "## ⏱️ Running for",
    )
    KEPT_STARTS: ClassVar[Tuple[str, ...]] = ("- ", "|", "#")
    LINE_MAX: ClassVar[int] = 400
    FACTS_TIMEOUT_S: ClassVar[int] = 150
    SECTION_TIMEOUT_S: ClassVar[int] = 90
    THROTTLE_TIMEOUT_S: ClassVar[int] = 30

    def __init__(
        self,
        main: Path,
        groups: Optional[TicketGroups] = None,
        group_report: Optional[GroupReport] = None,
        paths: Optional[ProgressPaths] = None,
        reader: Optional[TranscriptReader] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the report.

        Args:
            main (Path): The main checkout: its tickets, its worktrees and its project folder of transcripts.
            groups (Optional[TicketGroups]): The groups. Defaults to new ones.
            group_report (Optional[GroupReport]): The icons, labels and pull requests. Defaults to one on ``groups``.
            paths (Optional[ProgressPaths]): Finds the runs. Defaults to one on ``main``.
            reader (Optional[TranscriptReader]): Reads the transcripts. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        transcripts = reader if reader else TranscriptReader(self.logger)
        located = paths if paths else ProgressPaths(transcripts, repository=main, logger=self.logger)
        formatter = ProgressFormat(self.logger)
        bars = ProgressBars(self.logger)
        commands = ReportCommands(self.logger)
        self.groups = groups if groups else TicketGroups(logger=self.logger)
        self.guard = ReportGuard(self.logger)
        self.reader = RunReader(located, transcripts, formatter)
        self.milestone = MilestoneSection(self.groups, group_report, bars, self.logger)
        self.runs = RunsSection(
            self.reader, self.groups.workflows, self.groups.rule.ledger, bars, formatter, self.logger
        )
        self.throttle = ThrottleReport()
        self.worktrees = WorktreesSection(commands, self.logger)
        self.machine = MachineSection(commands, self.logger)
        self.running_for = RunningForSection(TimingsReport(located, transcripts, formatter, self.logger), formatter)

    ############################
    # Internal Helpers Methods #
    ############################

    def _item(self, line: str) -> str:
        """Return a line of a section as a list item, a table row, a heading or a blank line, cut to ``LINE_MAX``.

        Args:
            line (str): A line of a section.

        Returns:
            str: The line as a list item, a table row, a heading or a blank line, cut to ``LINE_MAX``.
        """
        self.logger.debug(
            "Returning a line of a section as a list item, a table row, a heading or a blank line, cut to ``LINE_MAX``."
        )
        item = line if not line.strip() or line.lstrip().startswith(self.KEPT_STARTS) else f"- {line}"
        return item if len(item) <= self.LINE_MAX else f"{item[: self.LINE_MAX - 1]}…"

    def _milestone_parts(self, main: Path, refs: List[str]) -> Tuple[List[str], List[str], Optional[GroupFacts]]:
        """Return the lines of sections 1 and 2, and the milestone's facts when they could be read.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The references of the milestone.

        Returns:
            Tuple[List[str], List[str], Optional[GroupFacts]]: The lines of sections 1 and 2, and the milestone's facts
                when they could be read.
        """
        self.logger.debug("Returning the lines of sections 1 and 2, and the milestone's facts when they could be read.")
        if not refs:
            line = "🧭 no milestone: the run names no ticket"
            return [line], [line], None
        value, warning = self.guard.call("milestone", partial(self.milestone.facts, main, refs), self.FACTS_TIMEOUT_S)
        if not isinstance(value, GroupFacts):
            return [warning], [warning], None
        first = self.guard.lines("milestone", partial(self.milestone.milestone_lines, main, value), 60)
        second = self.guard.lines("waiting tickets", partial(self.milestone.waiting_lines, main, value), 60)
        return first, second, value

    ############################
    # Publicly Exposed Methods #
    ############################

    def milestone_of(self, run: Path) -> List[str]:
        """Return the milestone a run belongs to: the phase of the ticket it works on.

        Args:
            run (Path): The folder of the run.

        Returns:
            List[str]: ``["P1"]`` for a run of ``T1.40``, empty when the run names no ticket.
        """
        self.logger.debug("Returning the milestone a run belongs to: the phase of the ticket it works on.")
        tickets = self.reader.read(run).tickets
        return [f"P{tickets[0][1:].split('.')[0]}"] if tickets else []

    def render(self, main: Path, refs: List[str], target: Optional[Path] = None) -> ProgressSnapshot:
        """Return the report of a milestone and its live runs.

        Args:
            main (Path): The main checkout.
            refs (List[str]): The milestone's references, such as ``["P1"]``; none for a run that names no ticket.
            target (Optional[Path]): The run a ``progress.py watch --run`` follows, listed whatever its state.

        Returns:
            ProgressSnapshot: The report, what may start, whether the group or the followed run ended, and the
                agents of the followed run still working.

        Notes:
            - **The live runs are read before the milestone**, so that a ticket whose run the 👥 Live runs section
              lists is counted as starting by the ``▶️ CAN START`` lines and the ✋ Waiting tickets of the same report:
              read after the milestone, the runs of T9.14 and T3.32, started seconds before, were listed live while the
              milestone offered T3.32 and held T9.14 back for T6.08 (2026-12-18, L-115).
        """
        value, warning = self.guard.call(
            "live runs", partial(self.runs.live_runs, main, target), self.SECTION_TIMEOUT_S
        )
        runs: List[LiveRun] = value if isinstance(value, list) else []
        first, second, facts = self._milestone_parts(main, refs)
        third = self.guard.lines("API throttle", partial(self.throttle.lines, main), self.THROTTLE_TIMEOUT_S)
        third += [warning] if warning else self.guard.lines("live runs", partial(self.runs.lines, main, runs), 60)
        fourth = self.guard.lines("worktrees", partial(self.worktrees.lines, main), self.SECTION_TIMEOUT_S)
        fifth = self.guard.lines("machine", self.machine.lines, self.SECTION_TIMEOUT_S)
        running = [row.ticket for row in facts.rows if row.state == "running"] if facts else []
        running += [ticket for run in runs if not run.ended for ticket in run.tickets if ticket not in running]
        sixth = self.guard.lines("running for", partial(self.running_for.lines, running), self.SECTION_TIMEOUT_S)
        milestone = " ".join(refs) or "workflow"
        out = [f"# 📋 {milestone} report · 🕒 {time.strftime('%H:%M')}"]
        for heading, lines in zip(self.SECTIONS, (first, second, third, fourth, fifth, sixth), strict=True):
            out += ["", heading, "", *[self._item(line) for line in lines]]
        followed = runs[0] if target and runs else None
        working = (
            tuple(agent.label for agent in followed.agents if agent.state == self.reader.states.WORKING)
            if followed and not followed.ended
            else ()
        )
        self.logger.info("Wrote the progress report of %s: %d live runs.", milestone, len(runs))
        return ProgressSnapshot(
            text="\n".join(out),
            startable=facts.startable if facts else (),
            group_ended=facts.ended if facts else False,
            run_ended=bool(followed and followed.ended),
            working=working,
        )
