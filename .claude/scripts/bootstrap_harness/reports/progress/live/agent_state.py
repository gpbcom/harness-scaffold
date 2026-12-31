from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Set, Tuple

# First-party imports
from bootstrap_harness.reports.progress.models.transcripts.agent_activity import AgentActivity


class AgentState:
    """The one place that decides an agent's state from its evidence.

    Attributes:
        DONE (str): The icon of an agent that finished.
        WORKING (str): The icon of an agent that works.
        BLOCKED (str): The icon of an agent that finished blocked.
        FAILED (str): The icon of an agent that failed.
        STOPPED (str): The icon of an agent the person stopped by hand.
        CAPPED (str): The icon of an agent that reached its turn limit.
        SILENT (str): The icon of an agent that has written nothing for too long.
        DEADLOCKED (str): The icon of a task blocked by a cycle of files owned by blocked tasks.
        SILENT_AFTER_S (int): The quiet, in seconds, after which an agent is silent.
        CALL_TIMEOUT_DEFAULT_S (int): The seconds waited on a tool call that gives no timeout.
        CALL_TIMEOUT_MAX_S (int): The most seconds any tool call is waited on, the Bash tool's longest timeout.
        logger (Logger): Logger instance.

    Notes:
        - ``SILENT_AFTER_S`` is 20 minutes, the longest quiet the harness already allows a run
          (``LiveWorkflows.RUN_STALLED_S``). It stands for the Proposed ``orchestrator.silent-after-s``.
        - A call with no timeout gets 600 s, Bash's longest.
        - **No call is waited on longer than the Bash tool's longest timeout**, ``BASH_MAX_TIMEOUT_MS`` of
          ``.claude/settings.json``: two hours. The verifier runs ``checks.py`` in one Bash call of that timeout,
          and a cap of one hour wrote a ticket ``⏹️ stopped`` while its verifier still ran past 60 minutes
          (2026-12-31, T9.20).
    """

    DONE: ClassVar[str] = "✅"
    WORKING: ClassVar[str] = "🔄"
    BLOCKED: ClassVar[str] = "⛔"
    FAILED: ClassVar[str] = "❌"
    STOPPED: ClassVar[str] = "⏹️"
    CAPPED: ClassVar[str] = "🧢"
    SILENT: ClassVar[str] = "🔇"
    DEADLOCKED: ClassVar[str] = "🪢"
    SILENT_AFTER_S: ClassVar[int] = 20 * 60
    CALL_TIMEOUT_DEFAULT_S: ClassVar[int] = 600
    CALL_TIMEOUT_MAX_S: ClassVar[int] = 2 * 60 * 60

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the rules.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _reaches(self, graph: Dict[str, Set[str]], start: str) -> bool:
        """Tell whether a task can come back to itself along the edges.

        Args:
            graph (Dict[str, Set[str]]): The edges, task to the tasks owning its blocking files.
            start (str): The task to start from.

        Returns:
            bool: ``True`` when ``start`` lies on a cycle.
        """
        seen: Set[str] = set()
        stack: List[str] = list(graph.get(start, set()))
        while stack:
            task = stack.pop()
            if task == start:
                return True
            if task in seen:
                continue
            seen.add(task)
            stack.extend(graph.get(task, set()))
        return False

    ############################
    # Publicly Exposed Methods #
    ############################

    def call_deadline(self, activity: AgentActivity) -> Optional[float]:
        """Return the moment up to which a pending tool call is waited on.

        Args:
            activity (AgentActivity): The agent's activity.

        Returns:
            Optional[float]: The deadline, ``None`` without a pending call.
        """
        if not activity.pending_tool or activity.pending_since is None:
            return None
        timeout_s = (
            activity.pending_timeout_s if activity.pending_timeout_s is not None else self.CALL_TIMEOUT_DEFAULT_S
        )
        return activity.pending_since + min(timeout_s, self.CALL_TIMEOUT_MAX_S)

    def capped(self, activity: AgentActivity, limit: Optional[int]) -> bool:
        """Tell whether an agent reached its turn limit.

        Args:
            activity (AgentActivity): The agent's activity.
            limit (Optional[int]): Its turn limit, ``None`` when unknown.

        Returns:
            bool: ``True`` when its turns reach the limit.
        """
        return limit is not None and activity.turns >= limit

    def state_of(
        self,
        done: bool,
        failed: bool,
        blocked: bool,
        run_ended: bool,
        hand_stopped: bool,
        activity: AgentActivity,
        limit: Optional[int],
        now: float,
    ) -> str:
        """Decide an agent's state, the first rule that holds winning.

        Args:
            done (bool): Whether the agent finished.
            failed (bool): Whether it failed.
            blocked (bool): Whether it finished blocked.
            run_ended (bool): Whether its run ended.
            hand_stopped (bool): Whether the person stopped it by hand.
            activity (AgentActivity): Its activity.
            limit (Optional[int]): Its turn limit.
            now (float): The current moment, in seconds since the epoch.

        Returns:
            str: The icon of its state.
        """
        is_capped = self.capped(activity, limit)
        deadline = self.call_deadline(activity)
        if failed:
            state = self.FAILED
        elif done and is_capped:
            state = self.CAPPED
        elif done and blocked:
            state = self.BLOCKED
        elif done:
            state = self.DONE
        elif run_ended and hand_stopped:
            state = self.STOPPED
        elif run_ended:
            state = self.FAILED
        elif is_capped:
            state = self.CAPPED
        elif deadline is not None and now <= deadline:
            state = self.WORKING
        elif activity.last_row_at is not None and now - activity.last_row_at > self.SILENT_AFTER_S:
            state = self.SILENT
        else:
            state = self.WORKING
        self.logger.debug("Agent state %s (turns %d, limit %s).", state, activity.turns, limit)
        return state

    def deadlocked(self, blocked: Dict[str, Tuple[str, ...]], owners: Dict[str, str]) -> Set[str]:
        """Return the blocked tasks that lie on a cycle of blocking files.

        Args:
            blocked (Dict[str, Tuple[str, ...]]): Each blocked task, with the files blocking it.
            owners (Dict[str, str]): Each file, with the task owning it in the plan.

        Returns:
            Set[str]: The tasks on a cycle, empty when there is none.
        """
        graph: Dict[str, Set[str]] = {}
        for task, files in blocked.items():
            graph[task] = {owners[name] for name in files if name in owners and owners[name] != task}
        found = {task for task in graph if self._reaches(graph, task)}
        self.logger.debug("Deadlocked tasks: %s.", sorted(found))
        return found
