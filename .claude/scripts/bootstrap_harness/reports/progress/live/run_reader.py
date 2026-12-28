from __future__ import annotations

# Standard library imports
import re
import time
from dataclasses import replace
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.live.agent_state import AgentState
from bootstrap_harness.reports.progress.live.run_journal import RunJournal
from bootstrap_harness.reports.progress.live.session_processes import SessionProcesses
from bootstrap_harness.reports.progress.live.turn_limits import TurnLimits
from bootstrap_harness.reports.progress.models.journal_agent import JournalAgent
from bootstrap_harness.reports.progress.models.report.live_run import LiveRun
from bootstrap_harness.reports.progress.models.report.run_agent import RunAgent
from bootstrap_harness.reports.progress.progress_format import ProgressFormat
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths
from bootstrap_harness.reports.progress.transcripts.transcript_reader import TranscriptReader


class RunReader:
    """Reads one workflow run: its phases, its agents and its tokens, for the progress report (TKT-9).

    Attributes:
        RUNNING_TYPES (Tuple[str, ...]): The journal events that say the workflow still runs.
        QUIET_END_S (int): The seconds a journal stays quiet, with every agent returned, before the run counts as ended.
        FAILED_WORDS (Tuple[str, ...]): The words of an end event that make the run failed or stopped.
        SESSION_EXITED (str): The end of a run whose session's process exited.
        TICKET_ID (re.Pattern[str]): A ticket ID in an agent's label.
        TASK_ID (re.Pattern[str]): A task ID in an agent's label, ``K`` and two or more digits.
        BLOCKED_WIDTH (int): The characters of each reason a blocked agent gives, before it is cut.
        paths (ProgressPaths): Finds the run's workflow script.
        reader (TranscriptReader): Reads the journal and the transcripts.
        formatter (ProgressFormat): Writes the models and the results.
        sessions (SessionProcesses): Tells whether the session that started the run still runs.
        states (AgentState): Decides each agent's state from its evidence.
        limits (TurnLimits): Gives each agent type's turn limit.
        clock (Callable[[], float]): Gives the current moment, in seconds since the epoch.
        logger (Logger): Logger instance.

    Notes:
        - It reads only the run's own files (its journal, its agents' transcripts and meta files) and never a
          session's transcript, so the report shows what each agent did without reading what it said.
        - **A run whose session's process exited has ended**, stopped, with no end event in its journal: its agents
          that had not returned show ❌, never 🔄 (L-66).
        - **One agent's failure marks that agent and never the run**: a journal event of another type that carries a
          started agent's key fails that agent, and the run goes on.
        - An agent whose ``result`` event holds ``"status": "failed"`` (what the workflows write) fails too, with its
          ``note`` or ``error`` as the detail.
        - A hand stop (``RunJournal.HAND_STOP_TYPE``) ends the run as stopped, not failed, with the reason the person
          gave (``progress.py stop --reason``): its agents that had not returned show ⏹️, never 🔄 (L-191).
        - **A hand stop counts only until the run resumes**: a ``started`` or ``launched`` event after it (a workflow
          resumed with the same run id) makes the run live again, its agents never ⏹️; a later stop gives its own
          reason (L-194).
        - An agent started again under the same key (a resumed run) is one row, read from its last start.
        - A run with none of the new evidence reads as it always did.
    """

    RUNNING_TYPES: ClassVar[Tuple[str, ...]] = ("launched", "started", "result")
    QUIET_END_S: ClassVar[int] = 90
    FAILED_WORDS: ClassVar[Tuple[str, ...]] = ("fail", "error", "abort", "kill", "stop", "cancel")
    SESSION_EXITED: ClassVar[str] = "stopped: its session's process exited"
    TICKET_ID: ClassVar[re.Pattern[str]] = re.compile(r"T\d{1,2}\.\d{2}")
    TASK_ID: ClassVar[re.Pattern[str]] = re.compile(r"\bK\d{2,}\b")
    BLOCKED_WIDTH: ClassVar[int] = 160

    def __init__(
        self,
        paths: Optional[ProgressPaths] = None,
        reader: Optional[TranscriptReader] = None,
        formatter: Optional[ProgressFormat] = None,
        sessions: Optional[SessionProcesses] = None,
        states: Optional[AgentState] = None,
        limits: Optional[TurnLimits] = None,
        clock: Optional[Callable[[], float]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            paths (Optional[ProgressPaths]): Finds the run's workflow script. Defaults to a new one.
            reader (Optional[TranscriptReader]): Reads the journal and the transcripts. Defaults to a new one.
            formatter (Optional[ProgressFormat]): Writes the models and the results. Defaults to a new one.
            sessions (Optional[SessionProcesses]): Tells whether a run's session still runs. Defaults to a new one.
            states (Optional[AgentState]): Decides each agent's state. Defaults to a new one.
            limits (Optional[TurnLimits]): Gives the turn limits. Defaults to a new one.
            clock (Optional[Callable[[], float]]): Gives the current moment. Defaults to ``time.time``.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.reader = reader if reader else TranscriptReader(self.logger)
        self.paths = paths if paths else ProgressPaths(self.reader, logger=self.logger)
        self.formatter = formatter if formatter else ProgressFormat(self.logger)
        self.sessions = sessions if sessions else SessionProcesses()
        self.states = states if states else AgentState(self.logger)
        self.limits = limits if limits else TurnLimits(logger=self.logger)
        self.clock = clock if clock else time.time

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_journal(
        self, run: Path
    ) -> Tuple[Dict[str, JournalAgent], List[str], Optional[str], Dict[str, str], Optional[str]]:
        """Read the journal of a run: its agents, their order, its end event, its failed agents and its hand stop.

        Args:
            run (Path): The folder of the run.

        Returns:
            Tuple[Dict[str, JournalAgent], List[str], Optional[str], Dict[str, str], Optional[str]]: The agents by
                key, the keys in start order, the end event (``None`` while the run lives), the failure detail of each
                failed agent by key, and the reason of the hand stop (``None`` when the person did not stop the run
                by hand or resumed the run since, ``RunJournal.DEFAULT_REASON`` when the record gives none).
        """
        self.logger.debug(
            "Reading the journal of a run: its agents by key, the keys in the order they started and its end event."
        )
        agents: Dict[str, JournalAgent] = {}
        order: List[str] = []
        ended: Optional[str] = None
        failures: Dict[str, str] = {}
        stop_reason: Optional[str] = None
        for event in self.reader.read_jsonl(run / "journal.jsonl"):
            kind = str(event.get("type", ""))
            key = str(event.get("key", ""))
            if kind in RunJournal.RESUME_TYPES and stop_reason is not None:
                self.logger.debug("Run %s resumed after its hand stop.", run.name)
                stop_reason, ended = None, None
            if kind == "started":
                if key not in agents:
                    order.append(key)
                agents[key] = JournalAgent(
                    event.get("label", "agent"), event.get("phase", ""), event.get("agentId", ""), False, None
                )
            elif kind == "result" and key in agents:
                agents[key] = replace(agents[key], done=True, result=event.get("result"))
                result = event.get("result")
                if isinstance(result, dict) and result.get("status") == "failed":
                    detail = str(result.get("note") or result.get("error") or "failed")
                    failures[key] = detail[: self.BLOCKED_WIDTH]
                    self.logger.debug("Agent %s returned a failed result.", key)
            elif kind == RunJournal.HAND_STOP_TYPE:
                stop_reason = stop_reason or str(event.get("reason") or RunJournal.DEFAULT_REASON)
                ended = kind
            elif kind not in self.RUNNING_TYPES and key in agents:
                detail = str(event.get("error") or event.get("result") or kind)
                failures[key] = detail[: self.BLOCKED_WIDTH]
                self.logger.debug("Agent %s failed on the event %s.", key, kind)
            elif kind not in self.RUNNING_TYPES and stop_reason is None:
                ended = kind
        return agents, order, ended, failures, stop_reason

    def _phase_states(
        self, phases: List[str], agents: Dict[str, JournalAgent], ended: Optional[str], stopped: bool = False
    ) -> Tuple[Tuple[str, str], ...]:
        """Return each phase of the workflow with its state icon.

        Args:
            phases (List[str]): The phases of the workflow, in order.
            agents (Dict[str, JournalAgent]): The agents of the journal, by key.
            ended (Optional[str]): The end event of the run, ``None`` while it lives.
            stopped (bool): Whether the person stopped the run by hand.

        Returns:
            Tuple[Tuple[str, str], ...]: Each phase with its state icon.

        Notes:
            - **A phase the hand stop cut shows ⏹️, never ✅**: an agent of it had not returned when the person
              stopped the run, so the phase was not done (L-191).
        """
        self.logger.debug("Returning each phase of the workflow with its state icon.")
        running_phases = {str(agent.phase) for agent in agents.values() if not agent.done}
        seen_phases = {str(agent.phase) for agent in agents.values()}
        states: List[Tuple[str, str]] = []
        for phase in phases or sorted(seen_phases):
            if phase in running_phases and not ended:
                states.append(("🔄", phase))
            elif phase in running_phases and stopped:
                states.append((AgentState.STOPPED, phase))
            elif phase in seen_phases:
                states.append(("✅", phase))
            else:
                states.append(("⬜", phase))
        return tuple(states)

    def _blocked_reasons(self, result: JsonTypes.Value) -> List[str]:
        """Return the files another task must fix before an agent goes on (TKT-19), each with its problem.

        Args:
            result (JsonTypes.Value): The parsed result of an agent.

        Returns:
            List[str]: One text per blocking file, with its problem.
        """
        self.logger.debug(
            "Returning the files another task must fix before an agent goes on (TKT-19), each with its problem."
        )
        if not isinstance(result, dict):
            return []
        blocked = result.get("blocked_by")
        reasons: List[str] = []
        for item in blocked if isinstance(blocked, list) else []:
            text = f"{item.get('file', '?')}: {item.get('problem', '')}" if isinstance(item, dict) else str(item)
            reasons.append(text[: self.BLOCKED_WIDTH])
        if not reasons and result.get("status") == "blocked":
            reasons.append("blocked, no file named")
        return reasons

    def _blocked_files(self, result: JsonTypes.Value) -> Tuple[str, ...]:
        """Return the files a result says block its agent.

        Args:
            result (JsonTypes.Value): The parsed result of an agent.

        Returns:
            Tuple[str, ...]: The ``file`` of each dict item of its ``blocked_by``.
        """
        self.logger.debug("Returning the files a result says block its agent.")
        blocked = result.get("blocked_by") if isinstance(result, dict) else None
        items = blocked if isinstance(blocked, list) else []
        return tuple(str(item["file"]) for item in items if isinstance(item, dict) and "file" in item)

    ############################
    # Publicly Exposed Methods #
    ############################

    def started_at(self, run: Path) -> float:
        """Return the moment a run started: the oldest change of its files.

        Args:
            run (Path): The folder of the run.

        Returns:
            float: The moment, in seconds since the epoch.
        """
        return min(path.stat().st_mtime for path in run.iterdir())

    def last_change(self, run: Path) -> float:
        """Return the moment a file of the run last changed: its journal, or an agent writing its transcript.

        Args:
            run (Path): The folder of the run.

        Returns:
            float: The moment, in seconds since the epoch.
        """
        return max(path.stat().st_mtime for path in run.iterdir())

    def now(self) -> float:
        """Return the current moment of the reader's clock.

        Returns:
            float: The moment, in seconds since the epoch.
        """
        return self.clock()

    def read(self, run: Path) -> LiveRun:
        """Return what a run did so far.

        Args:
            run (Path): The folder of the run, with its ``journal.jsonl``.

        Returns:
            LiveRun: Its phases, its agents (state, model, time, tokens, result) and its tokens by model.
        """
        meta = self.paths.workflow_meta(run)
        agents, order, ended, failures, stop_reason = self._read_journal(run)
        stopped = stop_reason is not None
        now = self.now()
        quiet_s = now - (run / "journal.jsonl").stat().st_mtime
        finished = all(agent.done or key in failures for key, agent in agents.items())
        if not ended and agents and finished and quiet_s > self.QUIET_END_S:
            ended = "completed"
        if not ended and self.sessions.run_alive(run) is False:
            self.logger.debug("Run %s ended with its session.", run.name)
            ended = self.SESSION_EXITED
        by_model: Dict[str, int] = {}
        rows: List[RunAgent] = []
        deadlines: List[float] = []
        for key in order:
            agent = agents[key]
            failed = key in failures
            stats = self.reader.agent_stats(run, str(agent.agent_id))
            activity = self.reader.agent_activity(run, str(agent.agent_id))
            limit = self.limits.limit_of(activity.agent_type)
            icon = self.formatter.model_icon(stats.model)
            by_model[icon] = by_model.get(icon, 0) + stats.used
            blocked = self._blocked_reasons(agent.result) if agent.done else []
            state = self.states.state_of(agent.done, failed, bool(blocked), bool(ended), stopped, activity, limit, now)
            deadline = self.states.call_deadline(activity)
            if deadline is not None and not agent.done and not failed and not ended:
                deadlines.append(deadline)
            parts: List[str] = []
            if failed:
                parts.append(f"❌ failed: {failures[key]}")
            if state == self.states.CAPPED:
                parts.append(f"🧢 capped at {activity.turns}/{limit} turns")
            if state == self.states.STOPPED:
                parts.append("⏹️ stopped by hand")
            waiting = state == self.states.WORKING and deadline is not None and now <= deadline
            if waiting and deadline is not None and activity.pending_since is not None:
                running = self.formatter.short(now - activity.pending_since)
                timeout = self.formatter.short(deadline - activity.pending_since)
                parts.append(f"⏳ {activity.pending_tool} call running for {running}, timeout {timeout}")
            if state == self.states.SILENT and activity.last_row_at is not None:
                parts.append(f"🔇 silent for {self.formatter.short(now - activity.last_row_at)}")
            parts.extend(f"⛔ blocked by {reason}" for reason in blocked)
            summary = self.formatter.summarise(agent.result) if agent.done else ""
            if summary:
                parts.append(summary)
            duration = stats.duration
            if state in (self.states.WORKING, self.states.SILENT) and activity.first_row_at is not None:
                duration = now - activity.first_row_at
            task = self.TASK_ID.search(str(agent.label))
            files = self._blocked_files(agent.result) if agent.done else ()
            rows.append(
                RunAgent(
                    state,
                    str(agent.label),
                    str(agent.phase),
                    icon,
                    duration,
                    stats.used,
                    " · ".join(parts),
                    task.group(0) if task else "",
                    files,
                    activity.turns,
                    limit,
                )
            )
        tickets = sorted(set(self.TICKET_ID.findall(" ".join(str(agent.label) for agent in agents.values()))))
        self.logger.debug("Read the run %s: %d agents.", run.name, len(rows))
        return LiveRun(
            run_id=run.name,
            workflow=meta.name,
            tickets=tuple(tickets),
            elapsed_s=now - self.started_at(run),
            last_change=self.last_change(run),
            ended=ended or "",
            failed=bool(ended) and not stopped and any(word in str(ended) for word in self.FAILED_WORDS),
            phases=self._phase_states(meta.phases, agents, ended, stopped),
            agents=tuple(rows),
            by_model=tuple(by_model.items()),
            stopped=stopped,
            stop_reason=stop_reason or "",
            waiting_until=max(deadlines) if deadlines else None,
        )
