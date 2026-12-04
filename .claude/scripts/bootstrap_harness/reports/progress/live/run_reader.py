from __future__ import annotations

# Standard library imports
import re
import time
from dataclasses import replace
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.reports.progress.live.session_processes import SessionProcesses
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
        BLOCKED_WIDTH (int): The characters of each reason a blocked agent gives, before it is cut.
        paths (ProgressPaths): Finds the run's workflow script.
        reader (TranscriptReader): Reads the journal and the transcripts.
        formatter (ProgressFormat): Writes the models and the results.
        sessions (SessionProcesses): Tells whether the session that started the run still runs.
        logger (Logger): Logger instance.

    Notes:
        - It reads only the run's own files (its journal, its agents' transcripts and meta files) and never a
          session's transcript, so the report shows what each agent did without reading what it said.
        - **A run whose session's process exited has ended**, stopped, with no end event in its journal: its agents
          that had not returned show ❌, never 🔄 (L-66).
    """

    RUNNING_TYPES: ClassVar[Tuple[str, ...]] = ("launched", "started", "result")
    QUIET_END_S: ClassVar[int] = 90
    FAILED_WORDS: ClassVar[Tuple[str, ...]] = ("fail", "error", "abort", "kill", "stop", "cancel")
    SESSION_EXITED: ClassVar[str] = "stopped: its session's process exited"
    TICKET_ID: ClassVar[re.Pattern[str]] = re.compile(r"T\d{1,2}\.\d{2}")
    BLOCKED_WIDTH: ClassVar[int] = 160

    def __init__(
        self,
        paths: Optional[ProgressPaths] = None,
        reader: Optional[TranscriptReader] = None,
        formatter: Optional[ProgressFormat] = None,
        sessions: Optional[SessionProcesses] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            paths (Optional[ProgressPaths]): Finds the run's workflow script. Defaults to a new one.
            reader (Optional[TranscriptReader]): Reads the journal and the transcripts. Defaults to a new one.
            formatter (Optional[ProgressFormat]): Writes the models and the results. Defaults to a new one.
            sessions (Optional[SessionProcesses]): Tells whether a run's session still runs. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.reader = reader if reader else TranscriptReader(self.logger)
        self.paths = paths if paths else ProgressPaths(self.reader, logger=self.logger)
        self.formatter = formatter if formatter else ProgressFormat(self.logger)
        self.sessions = sessions if sessions else SessionProcesses(self.logger)

    ############################
    # Internal Helpers Methods #
    ############################

    def _read_journal(self, run: Path) -> Tuple[Dict[str, JournalAgent], List[str], Optional[str]]:
        """Read the journal of a run: its agents by key, the keys in the order they started and its end event.

        Args:
            run (Path): The folder of the run.

        Returns:
            Tuple[Dict[str, JournalAgent], List[str], Optional[str]]: The agents by key, the keys in start order
                and the end event, ``None`` while the run lives.
        """
        self.logger.debug(
            "Reading the journal of a run: its agents by key, the keys in the order they started and its end event."
        )
        agents: Dict[str, JournalAgent] = {}
        order: List[str] = []
        ended: Optional[str] = None
        for event in self.reader.read_jsonl(run / "journal.jsonl"):
            kind = str(event.get("type", ""))
            key = str(event.get("key", ""))
            if kind == "started":
                agents[key] = JournalAgent(
                    event.get("label", "agent"), event.get("phase", ""), event.get("agentId", ""), False, None
                )
                order.append(key)
            elif kind == "result" and key in agents:
                agents[key] = replace(agents[key], done=True, result=event.get("result"))
            elif kind not in self.RUNNING_TYPES:
                ended = kind
        return agents, order, ended

    def _phase_states(
        self, phases: List[str], agents: Dict[str, JournalAgent], ended: Optional[str]
    ) -> Tuple[Tuple[str, str], ...]:
        """Return each phase of the workflow with its state icon.

        Args:
            phases (List[str]): The phases of the workflow, in order.
            agents (Dict[str, JournalAgent]): The agents of the journal, by key.
            ended (Optional[str]): The end event of the run, ``None`` while it lives.

        Returns:
            Tuple[Tuple[str, str], ...]: Each phase with its state icon.
        """
        self.logger.debug("Returning each phase of the workflow with its state icon.")
        running_phases = {str(agent.phase) for agent in agents.values() if not agent.done}
        seen_phases = {str(agent.phase) for agent in agents.values()}
        states: List[Tuple[str, str]] = []
        for phase in phases or sorted(seen_phases):
            if phase in running_phases and not ended:
                states.append(("🔄", phase))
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

    def read(self, run: Path) -> LiveRun:
        """Return what a run did so far.

        Args:
            run (Path): The folder of the run, with its ``journal.jsonl``.

        Returns:
            LiveRun: Its phases, its agents (state, model, time, tokens, result) and its tokens by model.
        """
        meta = self.paths.workflow_meta(run)
        agents, order, ended = self._read_journal(run)
        quiet_s = time.time() - (run / "journal.jsonl").stat().st_mtime
        if not ended and agents and all(agent.done for agent in agents.values()) and quiet_s > self.QUIET_END_S:
            ended = "completed"
        if not ended and self.sessions.run_alive(run) is False:
            self.logger.debug("Run %s ended with its session.", run.name)
            ended = self.SESSION_EXITED
        by_model: Dict[str, int] = {}
        rows: List[RunAgent] = []
        for key in order:
            agent = agents[key]
            stats = self.reader.agent_stats(run, str(agent.agent_id))
            icon = self.formatter.model_icon(stats.model)
            by_model[icon] = by_model.get(icon, 0) + stats.used
            blocked = self._blocked_reasons(agent.result) if agent.done else []
            state = ("⛔" if blocked else "✅") if agent.done else ("❌" if ended else "🔄")
            summary = self.formatter.summarise(agent.result) if agent.done else ""
            result = " · ".join([f"⛔ blocked by {reason}" for reason in blocked] + ([summary] if summary else []))
            rows.append(RunAgent(state, str(agent.label), str(agent.phase), icon, stats.duration, stats.used, result))
        tickets = sorted(set(self.TICKET_ID.findall(" ".join(str(agent.label) for agent in agents.values()))))
        self.logger.debug("Read the run %s: %d agents.", run.name, len(rows))
        return LiveRun(
            run_id=run.name,
            workflow=meta.name,
            tickets=tuple(tickets),
            elapsed_s=time.time() - self.started_at(run),
            last_change=self.last_change(run),
            ended=ended or "",
            failed=bool(ended) and any(word in str(ended) for word in self.FAILED_WORDS),
            phases=self._phase_states(meta.phases, agents, ended),
            agents=tuple(rows),
            by_model=tuple(by_model.items()),
        )
