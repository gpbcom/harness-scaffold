from __future__ import annotations

# Standard library imports
import json
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional


class RunJournal:
    """Records the hand stop of a workflow run in its ``journal.jsonl`` (REQ-T06-13).

    Attributes:
        HAND_STOP_TYPE (str): The ``type`` of the journal line that says the person stopped the run.
        DEFAULT_REASON (str): The reason written when the person gives none.
        JOURNAL (str): The name of a run's journal file.
        TIME_FORMAT (str): The format of the time of the line.
        logger (Logger): Logger instance.

    Notes:
        - **The record is written once**: a run already stopped by hand is left unchanged (TKT-23).
    """

    HAND_STOP_TYPE: ClassVar[str] = "stopped-by-hand"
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
    # Publicly Exposed Methods #
    ############################

    def stopped_by_hand(self, run: Path) -> bool:
        """Tell whether the journal of a run holds a hand stop.

        Args:
            run (Path): The folder of the run.

        Returns:
            bool: True when a journal line has the hand stop type, False otherwise, a missing journal included.
        """
        journal = run / self.JOURNAL
        if not journal.is_file():
            self.logger.debug("No journal in %s.", run.name)
            return False
        for line in journal.read_text(encoding="utf-8").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if isinstance(event, dict) and event.get("type") == self.HAND_STOP_TYPE:
                return True
        return False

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
