from __future__ import annotations

# Standard library imports
import json
import os
import re
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.live.agent_state import AgentState
from bootstrap_harness.reports.progress.live.session_processes import SessionProcesses
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader


class LiveWorkflows:
    """The workflow runs going on now, the ticket workflows or any other, read from the journals of Claude Code.

    Attributes:
        PLAN_WORKFLOW (str): The workflow that writes a ticket's plan.
        RUN_WORKFLOW (str): The workflow that runs a ticket's plan.
        JOURNAL_TYPES (FrozenSet[str]): The events of a journal while its run goes on, an agent's ``failed`` one
            included: the run retries or reports it, and a run that ends on it goes quiet like any other.
        JOURNAL_QUIET_S (int): The longest gap between two agents of a run.
        RUN_STALLED_S (int): How long a run may leave its files untouched before it counts as killed.
        TICKET_IN_LABEL (re.Pattern[str]): A ticket ID in the label of an agent.
        CONFIG_ENV (str): The variable that moves Claude Code's configuration folder.
        GATE_PHASE (str): The phase of a ``ticket-run``'s agents before its first wave.
        INPUT_HASH (str): The key of a journal's ``launched`` line that fingerprints the arguments of the run.
        sessions (SessionProcesses): Tells whether the session that started a run still runs.
        reader (TranscriptReader): Reads the transcripts of a run's agents, for their pending tool calls.
        states (AgentState): Gives the deadline of a pending tool call.
        logger (Logger): Logger instance.

    Notes:
        - The transcripts are under ``CLAUDE_CONFIG_DIR`` when it is set, as when the project runs on its own Claude
          account, else under ``~/.claude`` (TKT-24).
        - A ticket being planned has no ``PLAN.md`` yet, or one its run still checks, so its files alone cannot tell
          it from a ticket nobody planned. Without this, ``watch`` of a group that ``/issue-plan`` is planning ended
          at its first report, every ticket "waiting for the person" (TKT-20).
        - A run records its ticket only at ``ticket_tree.py prepare``, after its gate, plan check and start rule.
          Until then the ticket looked approved and free: ``watch`` printed ``CAN START`` for it, and for every
          ticket sharing its area, so ``/issue-run`` could start a ticket twice or start two tickets on the same
          files (2026-11-28, T1.08 then T1.20 and T1.29 in ``backend/devops``, TKT-16).
        - ``running_runs`` tells the branch verdicts which worker worktrees a run still uses (TKT-25): the others are
          judged like any branch, so that ``prune`` and ``sync`` remove what finished runs left.
        - **One rule of a stalled run for every reader** (``stalled``): the milestone of ``watch``, the start rule and
          the 👥 Live runs section of the report. The milestone once read only the 20 minutes of file changes, and the
          Live runs section also the deadline of a pending tool call: a verifier 20 minutes into one Bash call of
          ``checks.py`` was listed live and its ticket written ``⏹️ stopped`` in the same report, and a second run of
          T5.28 was started on it (2026-12-18, TKT-9, L-109).
        - **A run that has just started names no ticket**: its journal holds only its ``launched`` line until its first
          agent starts. It takes the ticket of another run of the same workflow with the same arguments
          (``INPUT_HASH``), so a re-run counts as live from its first line.
        - **No run is started on a live ticket** (``blocking_runs``): the start rule once let every open ticket pass,
          as a ticket continuing its run, whether or not that run still worked (2026-12-23, TKT-16, TKT-11).
    """

    PLAN_WORKFLOW: ClassVar[str] = "ticket-plan"
    RUN_WORKFLOW: ClassVar[str] = "ticket-run"
    JOURNAL_TYPES: ClassVar[FrozenSet[str]] = frozenset({"launched", "started", "result", "failed"})
    JOURNAL_QUIET_S: ClassVar[int] = 90
    RUN_STALLED_S: ClassVar[int] = 20 * 60
    TICKET_IN_LABEL: ClassVar[re.Pattern[str]] = re.compile(r"T\d+\.\d{2}")
    CONFIG_ENV: ClassVar[str] = "CLAUDE_CONFIG_DIR"
    GATE_PHASE: ClassVar[str] = "Gate"
    INPUT_HASH: ClassVar[str] = "inputSha256"

    def __init__(
        self,
        sessions: Optional[SessionProcesses] = None,
        reader: Optional[TranscriptReader] = None,
        states: Optional[AgentState] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reading of the journals.

        Args:
            sessions (Optional[SessionProcesses]): Tells whether a run's session still runs. Defaults to a new one.
            reader (Optional[TranscriptReader]): Reads the agents' transcripts. Defaults to a new one.
            states (Optional[AgentState]): Gives the deadline of a pending tool call. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.sessions = sessions if sessions else SessionProcesses()
        self.reader = reader if reader else TranscriptReader()
        self.states = states if states else AgentState()

    ############################
    # Internal Helpers Methods #
    ############################

    def _waiting_until(self, run: Path, events: List[JsonTypes.Object]) -> Optional[float]:
        """Return the latest deadline of a tool call an agent of a run that has not returned is still inside.

        Args:
            run (Path): The folder of the run.
            events (List[JsonTypes.Object]): The events of its journal.

        Returns:
            Optional[float]: The deadline, in seconds since the epoch, or None when no such agent waits on a call.

        Notes:
            - The deadline is ``AgentState.call_deadline``'s, the one ``RunReader`` gives the 👥 Live runs section.
        """
        returned = {str(event.get("key")) for event in events if event.get("type") in ("result", "failed")}
        waiting = [
            str(event.get("agentId") or event.get("key"))
            for event in events
            if event.get("type") == "started" and str(event.get("key")) not in returned
        ]
        deadlines = [self.states.call_deadline(self.reader.agent_activity(run, agent)) for agent in waiting]
        found = [deadline for deadline in deadlines if deadline is not None]
        self.logger.debug("Run %s: %d agents inside a tool call.", run.name, len(found))
        return max(found) if found else None

    def _active_events(self, run: Path, now: float) -> Optional[List[JsonTypes.Object]]:
        """Return the events of a workflow run's journal while the run still runs.

        Args:
            run (Path): The folder of the run, with its ``journal.jsonl``.
            now (float): The time now.

        Returns:
            Optional[List[JsonTypes.Object]]: The events, or None when the run ended, stalled or has no journal.

        Notes:
            - **The one rule of a run that still runs**, for ``plan_run_active``, ``live_tickets`` and
              ``running_runs``: it has no end event, it has not ``stalled`` (a file of it changed in the last 20
              minutes, or an agent of it is still inside a tool call within its deadline, at most one hour), and an
              agent has not returned or its journal changed in the last 90 seconds (the gap between two agents).
            - **An agent that failed has returned, and never ends its run** (L-227): the run goes on, retries the
              agent or reports the failure, so a ``failed`` event is no end event. A run that ends on it is dead once
              its journal stays quiet for 90 seconds.
            - **A run whose session's process exited is dead at once**, whatever its journal says: a session restart
              writes no end event, and its runs held their tickets and areas for 20 minutes (L-66).
            - The times are read before the journal, so that the many runs that ended long ago cost one ``stat``.
        """
        journal = run / "journal.jsonl"
        try:
            newest = max(path.stat().st_mtime for path in run.iterdir())
            quiet_s = now - journal.stat().st_mtime
            if now - newest > max(self.RUN_STALLED_S, AgentState.CALL_TIMEOUT_MAX_S):
                self.logger.debug("Run %s stalled long ago.", run.name)
                return None
            lines = journal.read_text(encoding="utf-8").splitlines()
        except (OSError, ValueError) as error:
            self.logger.debug("Run %s has no readable journal: %s.", run.name, type(error).__name__)
            return None
        events: List[JsonTypes.Object] = []
        for line in lines:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                self.logger.warning("Run %s: skipped a journal line that is not JSON.", run.name)
                continue
        if any(str(event.get("type", "")) not in self.JOURNAL_TYPES for event in events):
            self.logger.debug("Run %s has an end event.", run.name)
            return None
        started = {str(event.get("key")) for event in events if event.get("type") == "started"}
        returned = {str(event.get("key")) for event in events if event.get("type") in ("result", "failed")}
        if started <= returned and quiet_s > self.JOURNAL_QUIET_S:
            self.logger.debug("Run %s is between two agents for too long.", run.name)
            return None
        waiting_until = self._waiting_until(run, events) if now - newest > self.RUN_STALLED_S else None
        if self.stalled(newest, waiting_until, now):
            self.logger.debug("Run %s stalled.", run.name)
            return None
        if self.sessions.run_alive(run) is False:
            self.logger.debug("Run %s died with its session.", run.name)
            return None
        self.logger.debug("Run %s still runs.", run.name)
        return events

    def _labelled_ticket(self, events: List[JsonTypes.Object]) -> Optional[str]:
        """Return the first ticket the labels of a journal's started agents name.

        Args:
            events (List[JsonTypes.Object]): The events of the journal.

        Returns:
            Optional[str]: The ticket ID, or None when no label names one.
        """
        labels = [str(event.get("label", "")) for event in events if event.get("type") == "started"]
        found = self.TICKET_IN_LABEL.search(" ".join(labels))
        self.logger.debug("%d labels read for a ticket.", len(labels))
        return found.group(0) if found else None

    def _launched_hash(self, line: str) -> str:
        """Return the fingerprint of the arguments a journal line records.

        Args:
            line (str): The first line of a journal.

        Returns:
            str: The fingerprint, empty when the line records none.
        """
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            self.logger.debug("A first journal line is not JSON.")
            return ""
        found = str(event.get(self.INPUT_HASH) or "") if isinstance(event, dict) else ""
        self.logger.debug("A journal line records %s.", "a fingerprint" if found else "no fingerprint")
        return found

    def _twin_ticket(self, run: Path, events: List[JsonTypes.Object], workflow: str) -> Optional[str]:
        """Return the ticket of another run of the same workflow that was given the same arguments.

        Args:
            run (Path): The folder of the run, ``<project>/<session>/subagents/workflows/<run>``.
            events (List[JsonTypes.Object]): The events of its journal.
            workflow (str): The workflow of the run.

        Returns:
            Optional[str]: The ticket ID, or None when the run records no fingerprint or no other run shares it.
        """
        wanted = next((str(event[self.INPUT_HASH]) for event in events if event.get(self.INPUT_HASH)), "")
        if not wanted or len(run.parents) < 4:
            self.logger.debug("Run %s records no arguments to compare.", run.name)
            return None
        for script in run.parents[3].glob(f"*/workflows/scripts/{workflow}-*.js"):
            other = script.parents[2] / "subagents" / "workflows" / script.name[len(workflow) + 1 : -len(".js")]
            if other.name == run.name:
                continue
            try:
                with (other / "journal.jsonl").open(encoding="utf-8") as journal:
                    if self._launched_hash(journal.readline()) != wanted:
                        continue
                    lines = journal.read().splitlines()
                ticket = self._labelled_ticket([json.loads(line) for line in lines])
            except (OSError, ValueError) as error:
                self.logger.debug("Run %s has no readable journal: %s.", other.name, type(error).__name__)
                continue
            if ticket:
                self.logger.debug("Run %s has the arguments of run %s of %s.", run.name, other.name, ticket)
                return ticket
        return None

    def _live_runs(self, main: Path, workflow: str) -> Dict[str, Tuple[str, List[JsonTypes.Object]]]:
        """Return every run of a workflow that still runs, with its ticket and the events of its journal.

        Args:
            main (Path): The main checkout.
            workflow (str): The workflow.

        Returns:
            Dict[str, Tuple[str, List[JsonTypes.Object]]]: The ticket and the events, by run ID.
        """
        now = time.time()
        found: Dict[str, Tuple[str, List[JsonTypes.Object]]] = {}
        for project in self.claude_projects(main):
            for script in project.glob(f"*/workflows/scripts/{workflow}-*.js"):
                run = script.parents[2] / "subagents" / "workflows" / script.name[len(workflow) + 1 : -len(".js")]
                events = self._active_events(run, now)
                if events is None:
                    continue
                ticket = self._labelled_ticket(events) or self._twin_ticket(run, events, workflow)
                if ticket:
                    found[run.name] = (ticket, events)
        self.logger.debug("%d live %s runs name a ticket.", len(found), workflow)
        return found

    def _at_gate(self, events: List[JsonTypes.Object]) -> bool:
        """Tell whether a run is at its gate: the agent it started last is a gate step that has not returned.

        Args:
            events (List[JsonTypes.Object]): The events of its journal.

        Returns:
            bool: True when it is.
        """
        started = [event for event in events if event.get("type") == "started"]
        returned = {str(event.get("key")) for event in events if event.get("type") in ("result", "failed")}
        self.logger.debug("A run started %d agents.", len(started))
        if not started:
            return False
        return started[-1].get("phase") == self.GATE_PHASE and str(started[-1].get("key")) not in returned

    ############################
    # Publicly Exposed Methods #
    ############################

    def stalled(self, last_change: float, waiting_until: Optional[float], now: float) -> bool:
        """Tell whether a run with no end event stalled, so counts as killed.

        Args:
            last_change (float): When a file of the run last changed, in seconds since the epoch.
            waiting_until (Optional[float]): The latest deadline of a tool call one of its agents is still inside,
                ``None`` when none is.
            now (float): The time now.

        Returns:
            bool: ``True`` when no file of it changed in ``RUN_STALLED_S`` and no agent of it waits on a tool call
            within its deadline.

        Notes:
            - **A step still inside a running tool call is live**, however long the call: a run is never stalled
              before the deadline of its pending call, so ``watch`` never writes its ticket ``⏹️ stopped`` while the
              👥 Live runs section lists it.
        """
        if waiting_until is not None and now <= waiting_until:
            self.logger.debug("A run waits on a tool call for %d more seconds.", int(waiting_until - now))
            return False
        return now - last_change > self.RUN_STALLED_S

    def claude_projects(self, main: Path) -> List[Path]:
        """Return the folders of Claude Code's transcripts for the main checkout.

        Args:
            main (Path): The main checkout.

        Returns:
            List[Path]: The folders, under ``CLAUDE_CONFIG_DIR`` when it is set, else under ``~/.claude`` (TKT-24).
        """
        self.logger.debug("Claude projects: main %s.", main)
        configured = os.environ.get(self.CONFIG_ENV, "").strip()
        config = Path(configured).expanduser() if configured else Path.home() / ".claude"
        names = {re.sub(r"[^A-Za-z0-9]", "-", str(path)) for path in (main, main.resolve())}
        return [config / "projects" / name for name in sorted(names)]

    def plan_run_active(self, run: Path, now: float, workflow: str = RUN_WORKFLOW) -> Optional[str]:
        """Return the ticket a workflow run works on while it still runs.

        Args:
            run (Path): The folder of the run, with its ``journal.jsonl``.
            now (float): The time now.
            workflow (str): The workflow of the run. Defaults to ``ticket-run``.

        Returns:
            Optional[str]: The ticket ID, or None when the run ended or names no ticket.

        Notes:
            A run still runs by the rule of ``_active_events``.
        """
        self.logger.debug("Plan run active: run %s.", run)
        events = self._active_events(run, now)
        if events is None:
            return None
        return self._labelled_ticket(events) or self._twin_ticket(run, events, workflow)

    def blocking_runs(self, main: Path, ticket: str, from_gate: bool) -> List[str]:
        """Return the live ``ticket-run`` runs that forbid starting a ticket.

        Args:
            main (Path): The main checkout.
            ticket (str): The ticket.
            from_gate (bool): Whether the gate of a run of the ticket asks, so that one of its live runs is the asker.

        Returns:
            List[str]: The run IDs, sorted, none when the ticket may be started.

        Notes:
            - A gate cannot tell which run it is in. It is let through when the only live run of the ticket is at its
              gate, which is then itself. Runs past their gate are others; two runs at their gate hold each other.
        """
        runs = {
            run: events for run, (named, events) in self._live_runs(main, self.RUN_WORKFLOW).items() if named == ticket
        }
        self.logger.debug("%s has %d live runs.", ticket, len(runs))
        if not from_gate:
            return sorted(runs)
        past = [run for run, events in runs.items() if not self._at_gate(events)]
        if len(runs) == 1 and not past:
            return []
        return sorted(past or runs)

    def running_runs(self, main: Path) -> Set[str]:
        """Return the IDs of every workflow run of the main checkout that still runs, whatever its workflow.

        Args:
            main (Path): The main checkout.

        Returns:
            Set[str]: The run IDs, such as ``wf_fe57dc66-93a``: the folder names of their journals.

        Notes:
            - A run's journal is ``<claude config>/projects/<project>/<session>/subagents/workflows/<run>/``, and the
              worktree of its agent number ``n`` is ``.claude/worktrees/<run>-<n>`` on ``worktree-<run>-<n>``.
            - A run still runs by the rule of ``_active_events``, the same as ``plan_run_active``.
        """
        now = time.time()
        found: Set[str] = set()
        for project in self.claude_projects(main):
            for run in project.glob("*/subagents/workflows/*"):
                if run.is_dir() and self._active_events(run, now) is not None:
                    found.add(run.name)
        self.logger.debug("%d workflow runs still run.", len(found))
        return found

    def live_tickets(self, main: Path, workflow: str) -> Set[str]:
        """Return the tickets a workflow (``ticket-plan`` or ``ticket-run``) works on now, read from its journals.

        Args:
            main (Path): The main checkout.
            workflow (str): The workflow.

        Returns:
            Set[str]: The ticket IDs.
        """
        found = {ticket for ticket, _ in self._live_runs(main, workflow).values()}
        self.logger.debug("%d tickets in a live %s workflow.", len(found), workflow)
        return found

    def planning_tickets(self, main: Path) -> Set[str]:
        """Return the tickets whose plan a ``ticket-plan`` workflow is writing now.

        Args:
            main (Path): The main checkout.

        Returns:
            Set[str]: The ticket IDs.
        """
        return self.live_tickets(main, self.PLAN_WORKFLOW)

    def starting_tickets(self, main: Path, running: Set[str]) -> Set[str]:
        """Return the tickets whose ``ticket-run`` workflow is live but not recorded as open yet.

        Args:
            main (Path): The main checkout.
            running (Set[str]): The tickets recorded as open.

        Returns:
            Set[str]: The ticket IDs.
        """
        return self.live_tickets(main, self.RUN_WORKFLOW) - running
