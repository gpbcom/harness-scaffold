from __future__ import annotations

# Standard library imports
import re
import subprocess
import sys
import time
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.reports.progress.coordinator.coordinator_page import CoordinatorPage
from bootstrap_harness.reports.progress.coordinator.coordinator_work import CoordinatorWork
from bootstrap_harness.reports.progress.events.events_log import EventsLog
from bootstrap_harness.reports.progress.live.run_journal import RunJournal
from bootstrap_harness.reports.progress.models.events.event_row import EventRow
from bootstrap_harness.reports.progress.models.exceptions import SEProgressRowInvalid
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths
from bootstrap_harness.reports.progress.report.progress_report import ProgressReport
from bootstrap_harness.reports.progress.timings.timings_report import TimingsReport
from bootstrap_harness.reports.progress.timings.timings_writer import TimingsWriter
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader
from bootstrap_harness.throttle.api_throttle import ApiThrottle


class ProgressCommand(HarnessCommand):
    """The command ``progress.py``: report the progress of the running workflow, the timings of a ticket and its events.

    Attributes:
        USAGE (str): What the command prints to stderr when its arguments are wrong.
        STOP_USAGE (str): The usage of ``stop``.
        STALL_S (int): The seconds without a change to the journal after which ``watch`` reports a stall and stops, when
            no agent of the run is working.
        DEFAULT_EVERY_S (int): The seconds between two reports of ``watch``.
        TICKET_PATTERN (re.Pattern[str]): A ticket ID, such as ``T1.07``.
        PHASE_PATTERN (re.Pattern[str]): A phase, such as ``P1``.
        paths (ProgressPaths): Finds the runs and the tickets' folders.
        reader (TranscriptReader): Reads the journals and the transcripts.
        clock (Callable[[], float]): Gives the current moment, in seconds since the epoch.
        sleep (Callable[[float], None]): Waits the seconds between two reports of ``watch``.
        logger (Logger): Logger instance.

    Notes:
        Report the progress of the running Claude Code workflow (ticket harness), exhaustively, with colour icons.

        Usage, from the repository root:
            python3 .claude/scripts/reports/progress.py watch [--every 120] [--run <run id>]
            python3 .claude/scripts/reports/progress.py once [--run <run id>]
            python3 .claude/scripts/reports/progress.py timings --ticket <ID> [--write] [--file <PROGRESS.md>]
            python3 .claude/scripts/reports/progress.py event --ticket <ID> --step <event> --result <result> [--by <who>]
                [--at <time>]
            python3 .claude/scripts/reports/progress.py event --ticket <ID> --row "| <event> | <by> | <result> |"
                [--row ...]
            python3 .claude/scripts/reports/progress.py review --ticket <ID> --start | --end
            python3 .claude/scripts/reports/progress.py coordinator --phase P1 [--since <time>] [--until <time>] [--write]
            python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]

        ``watch`` and ``once`` report the progress of a workflow (TKT-9), ``timings`` measures a ticket from the transcripts
        of its runs (TKT-10), ``event`` and ``review`` add timed rows to the 📝 Events table of ``PROGRESS.md`` (TKT-10,
        TKT-18), and ``coordinator`` measures the work of the main session outside the ticket workflows (TKT-30), and ``stop`` records in a run's journal that
        the person stopped it by hand (REQ-T06-13). Running without arguments prints the full usage.
        - ``watch`` and ``once`` print the report relayed to the person every two minutes during a ticket run (TKT-9):
          ``ProgressReport``, the one template ``tickets.py watch`` prints too, for the milestone of the run's ticket.
        - ``timings``, ``event``, ``review`` and ``coordinator`` write the figures and the rows of TKT-10, TKT-18 and
          TKT-30.
        - It exits 2 on wrong arguments, 1 when no workflow is found or a run stalls, and 0 otherwise.
        - **A quiet journal is a stall only when no agent of the run is working**: an agent inside one long tool call
          (the full test suite of a verifier, 23 minutes) writes nothing to the journal until the call ends, and the
          watch of T9.12's healthy run stopped after 20 minutes (2026-12-28). While an agent works, ``watch`` goes on
          reporting, with one ⏳ line after the report.
    """  # noqa: E501

    USAGE: ClassVar[
        str
    ] = """Report the progress of the running Claude Code workflow (ticket harness), exhaustively, with colour icons.

Usage, from the repository root:
    python3 .claude/scripts/reports/progress.py watch [--every 120] [--run <run id>]
    python3 .claude/scripts/reports/progress.py once [--run <run id>]

``watch`` prints one report every ``--every`` seconds (default 120, rule TKT-9) and exits when the workflow ends (an end
event, or every agent returned and the journal quiet for 90 seconds), or
after 20 minutes without any change to the journal while no agent of the run is working (stalled): an agent inside a
long tool call keeps the watch going, with a ⏳ line after the report. Arm it with the Monitor tool: each report is one notification, one
Markdown block in six sections (milestone, waiting tickets, live runs, worktrees and pull requests, machine, running
for), the same template as tickets.py watch (docs/harness/progress-report.md). ``once`` prints a single report.
Without ``--run``, the most recently changed workflow of this project is used.

    python3 .claude/scripts/reports/progress.py timings --ticket <ID> [--write] [--file <PROGRESS.md>]

``timings`` measures a ticket from the transcripts of every workflow run that worked on it (ticket-plan, ticket-run,
re-runs): the overall time, the time agents worked, the time waiting between runs, and per run, per phase and per step
the start, end and elapsed time (rule TKT-10). ``--write`` puts the result into ``docs/tickets/<ID>/PROGRESS.md``
between the ``<!-- timings -->`` markers (appended at the end if missing), or into the ``--file`` given (a harness
worktree measuring finished tickets writes its own copy, never the main checkout's); without it, the Markdown is printed.

    python3 .claude/scripts/reports/progress.py event --ticket <ID> --step <event> --result <result> [--by <who>] [--at <time>]
    python3 .claude/scripts/reports/progress.py event --ticket <ID> --row "| <event> | <by> | <result> |" [--row ...]

``event`` appends timed rows to the 📝 Events table of ``PROGRESS.md`` (``| Time | Event | By | Result |``, TKT-10),
with the time of ``--at`` or the current minute, ``--by`` defaulting to ``workflow``. A row already in the table
(same time, event, by and result) is not added again, so the same command can run twice (TKT-23). ``--file``
names another ``PROGRESS.md`` than the ticket's (the tests use it), for ``review`` too.

    python3 .claude/scripts/reports/progress.py review --ticket <ID> --start | --end

``review`` records the person's code review of TKT-18: ``--start`` when the person starts reading the diff, ``--end``
when they are done (before or as they approve the push). Run twice, it adds nothing.

    python3 .claude/scripts/reports/progress.py coordinator --phase P1 [--since <time>] [--until <time>] [--write]

``coordinator`` measures the work of the main session and of the agents it started outside the ticket workflows
(the Agent tool), from their transcripts: the active time and the tokens by model, split by the branch they worked
on (harness and fix branches, the tickets' branch, the rest). The window starts at the first ticket of the phase
(its timings) unless ``--since`` says otherwise, and ends now unless ``--until`` does. ``--write`` puts it into
``docs/tickets/HARNESS-WORK-P<n>.md``, which ``efficiency.py collect`` reads (TKT-30).

    python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]

``stop`` records in the journal of the run that the person stopped it by hand (a ``stopped-by-hand`` line with
its time and ``--reason``), so that the report shows ⏹️ stopped by hand, and gives back the API throttle slots its
agents that never finished still hold, since a stopped agent gets no SubagentStop hook (TKT-35). Run twice, it prints
``already recorded`` and adds nothing (TKT-23). It exits 2 without ``--run`` and 1 when the run is not found.

Tokens count each API call once: a transcript writes one row per content block of a reply, each with the reply's
whole usage, so the rows of one message id are counted once.

Legend: 🏁 ended · ⏳ running · ❌ failed · ⚠️ stalled | steps ✅ done 🔄 running ⬜ waiting | agents ⛔ blocked |
models 🟣 opus 🔵 sonnet 🟢 haiku 🟠 fable ⚪ other | 🪙 tokens (input + output, cache reads excluded) |
bars 🟦 in progress 🟩 complete ▫️ left |
⏹️ stopped by hand · 🧢 capped at its turn limit · 🔇 silent · 🪢 deadlocked.
"""  # noqa: E501
    STALL_S: ClassVar[int] = 20 * 60
    DEFAULT_EVERY_S: ClassVar[int] = 120
    TICKET_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"T\d{1,2}\.\d{2}")
    PHASE_PATTERN: ClassVar[re.Pattern[str]] = re.compile(r"P\d+")
    TIMINGS_USAGE: ClassVar[str] = "usage: progress.py timings --ticket T0.01 [--write] [--file <PROGRESS.md>]"
    COORDINATOR_USAGE: ClassVar[str] = (
        "usage: progress.py coordinator --phase P1 [--since <time>] [--until <time>] [--write]"
    )
    REVIEW_USAGE: ClassVar[str] = "usage: progress.py review --ticket T0.01 --start | --end"
    STOP_USAGE: ClassVar[str] = "usage: progress.py stop --run <run id> [--reason <text>]"
    EVENT_USAGE: ClassVar[str] = (
        "usage: progress.py event --ticket T0.01 --step <event> --result <result> [--by <who>] [--at <time>]"
    )

    def __init__(
        self,
        paths: Optional[ProgressPaths] = None,
        clock: Optional[Callable[[], float]] = None,
        sleep: Optional[Callable[[float], None]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            paths (Optional[ProgressPaths]): Finds the runs and the tickets' folders. Defaults to a new one.
            clock (Optional[Callable[[], float]]): Gives the current moment. Defaults to ``time.time``.
            sleep (Optional[Callable[[float], None]]): Waits between two reports. Defaults to ``time.sleep``.
            logger (Optional[Logger]): Logger instance.
        """
        super().__init__(logger if logger else getLogger(__name__))
        self.reader = TranscriptReader(self.logger)
        self.paths = paths if paths else ProgressPaths(self.reader, logger=self.logger)
        self.clock = clock if clock else time.time
        self.sleep = sleep if sleep else time.sleep

    ############################
    # Internal Helpers Methods #
    ############################

    def _option(self, args: List[str], name: str) -> str:
        """Return the value that follows an option, empty when the option is missing or last.

        Args:
            args (List[str]): The command line arguments.
            name (str): The option to look for.

        Returns:
            str: The value that follows the option, or an empty string.
        """
        return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else ""

    def _refuse(self, usage: str) -> int:
        """Print a usage to stderr and return the exit code of wrong arguments.

        Args:
            usage (str): The usage text to print.

        Returns:
            int: The exit code of wrong arguments, 2.
        """
        self.logger.info("Refused the arguments of progress.py.")
        print(usage, file=sys.stderr)
        return 2

    def _timings(self, args: List[str]) -> int:
        """Print or write the timings of a ticket.

        Args:
            args (List[str]): The arguments after the sub-command.

        Returns:
            int: The exit code of the command.
        """
        self.logger.debug("Printing or write the timings of a ticket.")
        ticket = args[args.index("--ticket") + 1] if "--ticket" in args else ""
        if not self.TICKET_PATTERN.fullmatch(ticket):
            return self._refuse(self.TIMINGS_USAGE)
        text = TimingsReport(self.paths, self.reader, logger=self.logger).render(ticket)
        target = Path(self._option(args, "--file")) if self._option(args, "--file") else None
        if "--write" in args:
            print(f"wrote {TimingsWriter(self.paths, self.logger).write(ticket, text, target)}")
        else:
            print(text)
        return 0

    def _coordinator(self, args: List[str]) -> int:
        """Print or write the coordinator's work of a phase.

        Args:
            args (List[str]): The arguments after the sub-command.

        Returns:
            int: The exit code of the command.
        """
        phase = self._option(args, "--phase")
        if not self.PHASE_PATTERN.fullmatch(phase):
            return self._refuse(self.COORDINATOR_USAGE)
        top = Path(
            subprocess.run(
                ["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=False
            ).stdout.strip()
            or "."
        )
        work = CoordinatorWork(self.paths, self.reader, self.logger)
        since_text, until_text = self._option(args, "--since"), self._option(args, "--until")
        since = datetime.fromisoformat(since_text).timestamp() if since_text else work.phase_start(top, int(phase[1:]))
        if since is None:
            self.logger.info("No ticket of %s has timings yet.", phase)
            print(f"No ticket of {phase} has timings yet: give --since.", file=sys.stderr)
            return 1
        until = datetime.fromisoformat(until_text).timestamp() if until_text else time.time()
        page = CoordinatorPage(work, logger=self.logger)
        text = page.render(phase, work.measure(since, until))
        if "--write" not in args:
            print(text)
            return 0
        path = top / "docs" / "tickets" / page.WORK_FILE.format(number=phase[1:])
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path}")
        return 0

    def _record(self, args: List[str]) -> int:
        """Run ``event``, ``review`` or ``coordinator``: what the progress script records besides the timings.

        Args:
            args (List[str]): The command line arguments, sub-command first.

        Returns:
            int: The exit code of the command.
        """
        command = args[0]
        if command == "coordinator":
            return self._coordinator(args)
        ticket = self._option(args, "--ticket")
        if not self.TICKET_PATTERN.fullmatch(ticket):
            return self._refuse(self.USAGE)
        target = Path(self._option(args, "--file")) if self._option(args, "--file") else None
        events = EventsLog(self.paths, logger=self.logger)
        if command == "review":
            if ("--start" in args) == ("--end" in args):
                return self._refuse(self.REVIEW_USAGE)
            added = events.review_event(ticket, "--start" in args, target)
        else:
            when = self._option(args, "--at") or time.strftime(events.EVENT_TIME)
            try:
                rows = [
                    events.parse_row(args[i + 1]) for i, arg in enumerate(args) if arg == "--row" and i + 1 < len(args)
                ]
            except SEProgressRowInvalid as error:
                self.logger.info("Refused a row of progress.py: %s", error)
                print(str(error), file=sys.stderr)
                return 2
            if self._option(args, "--step"):
                by = self._option(args, "--by") or "workflow"
                rows.append((self._option(args, "--step"), by, self._option(args, "--result")))
            if not rows or not all(event and result for event, _, result in rows):
                return self._refuse(self.EVENT_USAGE)
            added = events.add_events(ticket, [EventRow(when, event, by, result) for event, by, result in rows], target)
        print("\n".join(added) if added else "already recorded")
        return 0

    def _release_slots(self, run: Path) -> int:
        """Give back the API throttle slots that the agents of a run stopped by hand still hold.

        Args:
            run (Path): The folder of the run.

        Returns:
            int: The number of slots released, 0 when none is held or the throttle cannot be reached.

        Notes:
            - **Only the run's own agents are released**: the ids its journal shows started and never finished, so an
              agent of another run keeps its slot.
            - A stopped agent gets no SubagentStop hook, so without this its slot stays held until ``max_hold_s`` or
              the end of the session (TKT-35). Run again, it finds no holder left and releases nothing (TKT-23).
        """
        agent_ids = RunJournal(self.logger).unfinished_agents(run)
        released = 0
        try:
            throttle = ApiThrottle()
            root = self.paths.main_checkout()
            for agent_id in agent_ids:
                released += throttle.release(root, agent_id)
        except OSError as error:
            self.logger.warning("The API throttle slots of run %s are not released (%s).", run.name, error)
        self.logger.info("Released %d running slots of the agents of run %s.", released, run.name)
        return released

    def _stop(self, args: List[str]) -> int:
        """Record that the person stopped a run by hand, and give back its unfinished agents' API throttle slots.

        Args:
            args (List[str]): The command line arguments, ``stop`` first.

        Returns:
            int: 2 on wrong arguments, 1 when the run is not found, 0 otherwise.
        """
        run_id = self._option(args, "--run")
        if not run_id:
            return self._refuse(self.STOP_USAGE)
        run = self.paths.find_run(run_id)
        if run is None:
            self.logger.info("No workflow run %s found for this project.", run_id)
            print(f"⚠️ No workflow run {run_id} found for this project.")
            return 1
        if RunJournal(self.logger).record_stop(run, self._option(args, "--reason")):
            print(f"recorded the stop of run {run_id}")
        else:
            print("already recorded")
        released = self._release_slots(run)
        if released:
            print(f"released {released} API throttle slots of its unfinished agents")
        return 0

    def _follow(self, run: Path, every: int, once: bool) -> int:
        """Print the progress report of a run every ``every`` seconds until the run ends or stalls.

        Args:
            run (Path): The folder of the run followed.
            every (int): The seconds between two reports.
            once (bool): Whether to print one report only.

        Returns:
            int: 0 when the run ended or one report was asked, 1 when it stalled.

        Notes:
            - **The journal quiet for ``STALL_S`` is a stall only when no agent of the run is working**
              (``ProgressSnapshot.working``): an agent inside one long tool call writes nothing to the journal until
              the call ends, so the watch goes on and prints one ⏳ line after the report. An agent stays working only
              until its call's deadline, or 20 minutes without a row (``AgentState``), so a stuck run still stops.
        """
        main = self.paths.main_checkout()
        report = ProgressReport(main, paths=self.paths, reader=self.reader, logger=self.logger)
        refs = report.milestone_of(run)
        last_change, last_size = self.clock(), -1
        while True:
            snapshot = report.render(main, refs, run)
            print(snapshot.text, flush=True)
            if once or snapshot.run_ended:
                return 0
            size = (run / "journal.jsonl").stat().st_size
            quiet_s = self.clock() - last_change
            if size != last_size:
                last_size, last_change = size, self.clock()
            elif quiet_s > self.STALL_S and snapshot.working:
                working = ", ".join(snapshot.working)
                self.logger.info(
                    "No change to the journal of %s for %d s, but %s still works.", run.name, quiet_s, working
                )
                print(
                    f"⏳ No change to the journal for {int(quiet_s // 60)} min, "
                    f"but the run is still working ({working}): the watch goes on.",
                    flush=True,
                )
            elif quiet_s > self.STALL_S:
                self.logger.warning("No progress in %s for %d minutes.", run.name, self.STALL_S // 60)
                print(
                    f"⚠️ No progress for {self.STALL_S // 60} min: "
                    "the workflow may be stalled or waiting for an approval.",
                    flush=True,
                )
                return 1
            self.sleep(every)

    ############################
    # Publicly Exposed Methods #
    ############################

    def handle(self, argv: List[str]) -> int:
        """Run the command the arguments name.

        Args:
            argv (List[str]): The action (``watch``, ``once``, ``timings``, ``event``, ``review``,
                ``coordinator``, ``stop``), then its options.

        Returns:
            int: 0 when done, 1 when no workflow is found, a run stalls or a phase has no timings, 2 on wrong arguments.
        """
        args = list(argv)
        if args and args[0] in ("event", "review", "coordinator"):
            return self._record(args)
        if args and args[0] == "stop":
            return self._stop(args)
        if args and args[0] == "timings":
            return self._timings(args)
        if not args or args[0] not in ("watch", "once"):
            return self._refuse(self.USAGE)
        every = int(args[args.index("--every") + 1]) if "--every" in args else self.DEFAULT_EVERY_S
        run_id = args[args.index("--run") + 1] if "--run" in args else None
        run = self.paths.find_run(run_id)
        if run is None:
            self.logger.info("No workflow found for this project.")
            print("⚠️ No workflow found for this project.")
            return 1
        return self._follow(run, every, args[0] == "once")
