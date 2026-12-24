from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from logging import Logger, getLogger
from typing import Callable, ClassVar, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.run.progress.deadlock.deadlock import DeadlockFinder
from hscaffold.model.engine.orchestrator.run.progress.agent.evidence.evidence import AgentEvidence
from hscaffold.model.engine.orchestrator.run.progress.agent.line.enums import AgentLineState
from hscaffold.model.engine.orchestrator.run.progress.agent.line.line import ProgressAgentLine
from hscaffold.model.engine.orchestrator.run.progress.run.evidence.evidence import RunEvidence
from hscaffold.model.engine.orchestrator.run.progress.run.snapshot.snapshot import RunSnapshot


class AgentStateJudge:
    """Tell each agent state apart from its own evidence (REQ-T06-13).

    Attributes:
        SILENT_AFTER_S (ClassVar[int]): The default time without a row after which a running agent is silent.
        CAPPED_TEXT (ClassVar[str]): What a capped agent is doing.
        DEADLOCKED_TEXT (ClassVar[str]): What a deadlocked agent is doing.
        SILENT_TEXT (ClassVar[str]): What an agent silent for several minutes, or none, is doing.
        SILENT_ONE_TEXT (ClassVar[str]): What an agent silent for one minute is doing.
        FAILED_TEXT (ClassVar[str]): What a failed agent is doing.
        STOPPED_TEXT (ClassVar[str]): What a stopped agent is doing.
        silent_after_s (int): The time without a row after which a running agent is silent, in seconds.
        now (Callable[[], datetime]): Gives the current time, timezone-aware.
        finder (DeadlockFinder): Finds the agents that block each other.
        logger (Logger): The logger of the judge.
    """

    SILENT_AFTER_S: ClassVar[int] = 300
    CAPPED_TEXT: ClassVar[str] = "capped, {turns} of {turn_limit} turns"
    DEADLOCKED_TEXT: ClassVar[str] = "deadlocked with {tasks}"
    SILENT_TEXT: ClassVar[str] = "silent for {minutes} minutes"
    SILENT_ONE_TEXT: ClassVar[str] = "silent for 1 minute"
    FAILED_TEXT: ClassVar[str] = "failed"
    STOPPED_TEXT: ClassVar[str] = "stopped"

    def __init__(
        self,
        silent_after_s: Optional[int] = None,
        now: Optional[Callable[[], datetime]] = None,
        finder: Optional[DeadlockFinder] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the judge.

        Args:
            silent_after_s (Optional[int]): The silence limit in seconds, ``SILENT_AFTER_S`` when ``None``.
            now (Optional[Callable[[], datetime]]): Gives the current time, the UTC clock when ``None``.
            finder (Optional[DeadlockFinder]): Finds the agents that block each other.
            logger (Optional[Logger]): The logger of the judge.
        """
        self.silent_after_s = self.SILENT_AFTER_S if silent_after_s is None else silent_after_s
        self.now = now if now else self._utc_now
        self.finder = finder if finder else DeadlockFinder()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _utc_now(self) -> datetime:
        """Read the UTC clock.

        Returns:
            datetime: The current time.
        """
        return datetime.now(UTC)

    def _in_call(self, evidence: Optional[AgentEvidence], now: datetime) -> bool:
        """Tell whether an agent is in a tool call that has not passed its timeout.

        Args:
            evidence (Optional[AgentEvidence]): The evidence of the agent.
            now (datetime): The time to judge at.

        Returns:
            bool: Whether the call is open and within its timeout.
        """
        if not evidence or not evidence.call_started_at or not evidence.call_timeout_s:
            self.logger.debug("No tool call with a timeout is open.")
            return False
        return (now - evidence.call_started_at).total_seconds() <= evidence.call_timeout_s

    def _marked(self, line: ProgressAgentLine, state: AgentLineState, doing: str) -> ProgressAgentLine:
        """Copy a line with another state.

        Args:
            line (ProgressAgentLine): The line.
            state (AgentLineState): The state of the copy.
            doing (str): What the agent of the copy is doing.

        Returns:
            ProgressAgentLine: The copy.
        """
        self.logger.debug("Agent of task %s is %s.", line.task_id, state.value)
        return line.model_copy(update={"state": state, "doing": doing})

    def _running(
        self, line: ProgressAgentLine, evidence: Optional[AgentEvidence], live: bool, now: datetime
    ) -> ProgressAgentLine:
        """Judge the line of a running agent that has not failed, is not capped and is not deadlocked.

        Args:
            line (ProgressAgentLine): The line of the running agent.
            evidence (Optional[AgentEvidence]): The evidence of the agent.
            live (bool): Whether the run's process is live.
            now (datetime): The time to judge at.

        Returns:
            ProgressAgentLine: The stopped or silent copy, or the line itself.
        """
        if not live:
            return self._marked(line, AgentLineState.STOPPED, self.STOPPED_TEXT)
        if self._in_call(evidence, now):
            self.logger.debug("Agent of task %s is in a tool call within its timeout.", line.task_id)
            return line
        if evidence and evidence.last_row_at:
            silent_s = (now - evidence.last_row_at).total_seconds()
            if silent_s > self.silent_after_s:
                return self._marked(line, AgentLineState.SILENT, self.silent_text(silent_s))
        self.logger.debug("Agent of task %s is running.", line.task_id)
        return line

    ############################
    # Publicly Exposed Methods #
    ############################

    def silent_text(self, silent_s: float) -> str:
        """Tell a silence in whole minutes.

        Args:
            silent_s (float): The time without a row, in seconds.

        Returns:
            str: The text of the silence.
        """
        minutes = int(silent_s // 60)
        self.logger.debug("Telling a silence of %d minutes.", minutes)
        return self.SILENT_ONE_TEXT if minutes == 1 else self.SILENT_TEXT.format(minutes=minutes)

    def state(
        self,
        line: ProgressAgentLine,
        evidence: Optional[AgentEvidence],
        partners: List[str],
        live: bool,
        now: datetime,
    ) -> ProgressAgentLine:
        """Judge the state of one agent.

        Args:
            line (ProgressAgentLine): The line of the agent.
            evidence (Optional[AgentEvidence]): The evidence of the agent.
            partners (List[str]): The tasks the agent is deadlocked with.
            live (bool): Whether the run's process is live.
            now (datetime): The time to judge at.

        Returns:
            ProgressAgentLine: A copy with the state and the doing changed, or the line itself.

        Notes:
            - The states take precedence in this order: failed, capped, deadlocked, stopped, silent.
            - Only a running agent can be stopped or silent.
        """
        if evidence and evidence.failed:
            return self._marked(line, AgentLineState.FAILED, self.FAILED_TEXT)
        if (
            evidence
            and evidence.turns is not None
            and evidence.turn_limit is not None
            and evidence.turns >= evidence.turn_limit
        ):
            text = self.CAPPED_TEXT.format(turns=evidence.turns, turn_limit=evidence.turn_limit)
            return self._marked(line, AgentLineState.CAPPED, text)
        if partners:
            text = self.DEADLOCKED_TEXT.format(tasks=", ".join(partners))
            return self._marked(line, AgentLineState.DEADLOCKED, text)
        if line.state != AgentLineState.RUNNING:
            self.logger.debug("Agent of task %s keeps its state.", line.task_id)
            return line
        return self._running(line, evidence, live, now)

    def judge(self, snapshot: RunSnapshot, evidence: Optional[RunEvidence]) -> RunSnapshot:
        """Judge the state of every agent of a snapshot.

        Args:
            snapshot (RunSnapshot): The snapshot of the run.
            evidence (Optional[RunEvidence]): The evidence of the run.

        Returns:
            RunSnapshot: The judged copy, or the snapshot given when there is no evidence.
        """
        if evidence is None:
            self.logger.debug("No evidence to judge the agents from.")
            return snapshot
        now = self.now()
        found = self.finder.partners({agent.task_id: agent.blocked_by for agent in evidence.agents})
        partners = {entry.task_id: entry.partners for entry in found}
        by_task = {agent.task_id: agent for agent in evidence.agents}
        lines = [
            self.state(line, by_task.get(line.task_id), partners.get(line.task_id, []), evidence.live, now)
            for line in snapshot.agents
        ]
        changed = sum(1 for before, after in zip(snapshot.agents, lines, strict=True) if before != after)
        self.logger.info("Judged the agents of a run, %d lines changed.", changed)
        return snapshot.model_copy(update={"agents": lines, "stopped": not evidence.live})
