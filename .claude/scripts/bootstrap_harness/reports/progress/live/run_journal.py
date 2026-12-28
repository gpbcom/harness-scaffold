from __future__ import annotations

# Standard library imports
import json
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class RunJournal:
    """Records the hand stop of a workflow run in its ``journal.jsonl`` (REQ-T06-13), and reads its unfinished agents.

    Attributes:
        HAND_STOP_TYPE (str): The ``type`` of the journal line that says the person stopped the run.
        RESUME_TYPES (Tuple[str, ...]): The ``type`` of the journal lines that say the run works again after a stop.
        DEFAULT_REASON (str): The reason written when the person gives none.
        JOURNAL (str): The name of a run's journal file.
        TIME_FORMAT (str): The format of the time of the line.
        logger (Logger): Logger instance.

    Notes:
        - **The record is written once**: a run already stopped by hand is left unchanged (TKT-23).
        - **A hand stop counts only until the run resumes**: a workflow resumed with the same run id appends its new
          ``started`` lines to the same journal, after the stop, so the run works again, and a later stop is recorded
          as a new line.
        - An agent of the run is unfinished when the journal holds its ``started`` line and no ``result`` of its key
          after it: a run stopped by hand kills such agents with no SubagentStop hook, so their API throttle slots
          are given back when the stop is recorded (TKT-35).
    """

    HAND_STOP_TYPE: ClassVar[str] = "stopped-by-hand"
    RESUME_TYPES: ClassVar[Tuple[str, ...]] = ("launched", "started")
    DEFAULT_REASON: ClassVar[str] = "stopped by the person"
    JOURNAL: ClassVar[str] = "journal.jsonl"
    TIME_FORMAT: ClassVar[str] = "%Y-%m-%dT%H:%M:%S"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the journal writer.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _events(self, run: Path) -> List[JsonTypes.Object]:
        """Return the events of the journal of a run, in order, each line that is no JSON object left out.

        Args:
            run (Path): The folder of the run.

        Returns:
            List[JsonTypes.Object]: The events, none when the run has no journal.
        """
        journal = run / self.JOURNAL
        if not journal.is_file():
            self.logger.debug("No journal in %s.", run.name)
            return []
        events: List[JsonTypes.Object] = []
        for line in journal.read_text(encoding="utf-8").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict):
                events.append(event)
        return events

    ############################
    # Publicly Exposed Methods #
    ############################

    def stopped_by_hand(self, run: Path) -> bool:
        """Tell whether the journal of a run holds a hand stop that no resume followed.

        Args:
            run (Path): The folder of the run.

        Returns:
            bool: True when a journal line has the hand stop type and no line of ``RESUME_TYPES`` comes after it,
                False otherwise, a missing journal included.
        """
        stopped = False
        for event in self._events(run):
            kind = event.get("type")
            if kind == self.HAND_STOP_TYPE:
                stopped = True
            elif kind in self.RESUME_TYPES:
                stopped = False
        self.logger.debug("The run %s is %sstopped by hand.", run.name, "" if stopped else "not ")
        return stopped

    def unfinished_agents(self, run: Path) -> List[str]:
        """Return the ids of the agents of a run that started and never returned a result.

        Args:
            run (Path): The folder of the run.

        Returns:
            List[str]: The agent ids, in the order they started, each once.

        Notes:
            - A key started again (a resumed run) keeps its earlier agent unfinished unless a result came before.
        """
        current: Dict[str, str] = {}
        started: List[str] = []
        finished: List[str] = []
        for event in self._events(run):
            kind, key, agent_id = str(event.get("type", "")), str(event.get("key", "")), event.get("agentId")
            if kind == "started" and isinstance(agent_id, str) and agent_id:
                current[key] = agent_id
                started.append(agent_id)
            elif kind == "result" and key in current:
                finished.append(current.pop(key))
        unfinished = [agent_id for agent_id in dict.fromkeys(started) if agent_id not in finished]
        self.logger.debug("%d of the %d agents of run %s never finished.", len(unfinished), len(started), run.name)
        return unfinished

    def record_stop(self, run: Path, reason: str = "", at: Optional[float] = None) -> bool:
        """Append the hand stop to the journal of a run, unless it is already there.

        Args:
            run (Path): The folder of the run.
            reason (str): Why the person stopped the run. Defaults to ``DEFAULT_REASON`` when empty.
            at (Optional[float]): The time of the stop, in seconds since the epoch. Defaults to now.

        Returns:
            bool: True when the line was written, False when the run was already stopped by hand.
        """
        if self.stopped_by_hand(run):
            self.logger.debug("The run %s is already stopped by hand.", run.name)
            return False
        stamp = time.strftime(self.TIME_FORMAT, time.localtime(at if at is not None else time.time()))
        line = json.dumps({"type": self.HAND_STOP_TYPE, "at": stamp, "reason": reason or self.DEFAULT_REASON})
        with (run / self.JOURNAL).open("a", encoding="utf-8") as journal:
            journal.write(line + "\n")
        self.logger.info("Recorded the stop of run %s by hand.", run.name)
        return True
