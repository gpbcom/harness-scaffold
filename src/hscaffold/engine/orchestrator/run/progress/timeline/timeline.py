from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.engine.orchestrator.run.progress.session.session import SessionProbe
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.engine.orchestrator.run.journal.event.enums import JournalEventKind
from hscaffold.model.engine.orchestrator.run.journal.event.event import JournalEvent
from hscaffold.model.engine.orchestrator.run.journal.journal import RunJournal
from hscaffold.model.engine.orchestrator.run.progress.run.status.enums import RunWatchState
from hscaffold.model.engine.orchestrator.run.progress.run.status.status import RunStatus


class RunTimeline:
    """Tell the state of a run from its journal, the time the journal last changed and its session.

    Attributes:
        RESUME_KINDS (ClassVar[List[JournalEventKind]]): The kinds of event that resume a run.
        SESSION_GONE_TEXT (ClassVar[str]): The reason of a run whose session process died.
        probe (SessionProbe): Tells whether the session process of a run is alive.
        logger (Logger): The logger of the timeline.
    """

    RESUME_KINDS: ClassVar[List[JournalEventKind]] = [JournalEventKind.LAUNCH, JournalEventKind.START]
    SESSION_GONE_TEXT: ClassVar[str] = "the session process is gone"

    def __init__(self, probe: Optional[SessionProbe] = None, logger: Optional[Logger] = None) -> None:
        """Create the timeline.

        Args:
            probe (Optional[SessionProbe]): Tells whether a session process is alive.
            logger (Optional[Logger]): The logger of the timeline.
        """
        self.probe = probe if probe else SessionProbe()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _last_resume(self, events: List[JournalEvent]) -> int:
        """Find the position of the last event that resumed the run.

        Args:
            events (List[JournalEvent]): The events of the run, in recorded order.

        Returns:
            int: The position of the last launch or start, ``-1`` when there is none.
        """
        positions = [position for position, event in enumerate(events) if event.kind in self.RESUME_KINDS]
        position = positions[-1] if positions else -1
        self.logger.debug("The last resume of the run is at position %d.", position)
        return position

    def _result(
        self,
        journal: RunJournal,
        run_state: RunWatchState,
        now: datetime,
        changed_at: Optional[datetime],
        reason: Optional[str] = None,
    ) -> RunStatus:
        """Build the status of a run.

        Args:
            journal (RunJournal): The journal of the run.
            run_state (RunWatchState): The state the rules gave the run.
            now (datetime): The current time.
            changed_at (Optional[datetime]): When the journal last changed, ``None`` when not known.
            reason (Optional[str]): Why the run is in its state.

        Returns:
            RunStatus: The status of the run.

        Notes:
            - A journal changed after ``now`` has been silent for no time, never a negative one.
        """
        silent_s = None if changed_at is None else max(0.0, (now - changed_at).total_seconds())
        status = RunStatus(
            ticket_id=journal.ticket,
            state=run_state,
            stopped_s=self.stopped_s(journal, now),
            silent_s=silent_s,
            reason=reason,
        )
        self.logger.info("The run of ticket %s is %s.", journal.ticket, run_state.value)
        return status

    ############################
    # Publicly Exposed Methods #
    ############################

    def stopped_s(self, journal: RunJournal, now: datetime) -> float:
        """Add up how long a run has been stopped by hand.

        Args:
            journal (RunJournal): The journal of the run.
            now (datetime): The current time, which ends a stop that nothing resumed.

        Returns:
            float: The sum, over each stop, of the seconds until the next resume or until ``now``.
        """
        total_s = 0.0
        stops: List[datetime] = []
        for event in journal.events:
            match event.kind:
                case JournalEventKind.STOP:
                    stops.append(event.time)
                case JournalEventKind.LAUNCH | JournalEventKind.START:
                    total_s += sum(max(0.0, (event.time - stop).total_seconds()) for stop in stops)
                    stops = []
        total_s += sum(max(0.0, (now - stop).total_seconds()) for stop in stops)
        self.logger.debug("The run of ticket %s was stopped for %.0f s.", journal.ticket, total_s)
        return total_s

    def state(
        self,
        journal: RunJournal,
        changed_at: Optional[datetime],
        now: datetime,
        stall_after_s: int,
        merged: bool = False,
    ) -> RunStatus:
        """Judge the state of a run.

        Args:
            journal (RunJournal): The journal of the run.
            changed_at (Optional[datetime]): When the journal last changed, ``None`` when not known.
            now (datetime): The current time.
            stall_after_s (int): How long a run with no running task may write nothing before it is stalled.
            merged (bool): Whether the pull request of the run's ticket is merged.

        Returns:
            RunStatus: The status of the run.

        Notes:
            - **The rules apply in this order:** merged, ended, stopped by hand, session gone, running task, stalled,
              then live.
            - Without any resume, every end and stop of the journal counts.
        """
        if merged:
            self.logger.debug("The run of ticket %s is merged.", journal.ticket)
            return self._result(journal, RunWatchState.MERGED, now, changed_at)
        position = self._last_resume(journal.events)
        later = journal.events[position + 1 :]
        if any(event.kind == JournalEventKind.END for event in later):
            self.logger.debug("The run of ticket %s recorded its end.", journal.ticket)
            failed = any(task.state == JournalTaskState.FAILED for task in journal.tasks)
            ended = RunWatchState.FAILED if failed else RunWatchState.ENDED
            return self._result(journal, ended, now, changed_at)
        stops = [event for event in later if event.kind == JournalEventKind.STOP]
        if stops:
            self.logger.debug("The run of ticket %s was stopped by hand.", journal.ticket)
            return self._result(journal, RunWatchState.STOPPED, now, changed_at, stops[-1].reason)
        if position < 0 or not self.probe.alive(journal.events[position].pid):
            self.logger.debug("The run of ticket %s has no live session.", journal.ticket)
            if journal.is_finished():
                return self._result(journal, RunWatchState.ENDED, now, changed_at)
            return self._result(journal, RunWatchState.STOPPED, now, changed_at, self.SESSION_GONE_TEXT)
        if any(task.state == JournalTaskState.RUNNING for task in journal.tasks):
            self.logger.debug("The run of ticket %s has a running task.", journal.ticket)
            return self._result(journal, RunWatchState.LIVE, now, changed_at)
        if changed_at is not None and (now - changed_at).total_seconds() > stall_after_s:
            self.logger.debug("The run of ticket %s is silent for over %d s.", journal.ticket, stall_after_s)
            return self._result(journal, RunWatchState.STALLED, now, changed_at)
        self.logger.debug("Nothing holds the run of ticket %s back.", journal.ticket)
        return self._result(journal, RunWatchState.LIVE, now, changed_at)
