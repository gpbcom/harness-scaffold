from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence


class ScriptQuarantine:
    """Decides whether a script is quarantined for being flaky too often (BR-F8-02).

    Attributes:
        FLAKY_RUNS (ClassVar[int]): The flaky runs of the window that quarantine a script.
        WINDOW_RUNS (ClassVar[int]): The latest runs that are looked at.
        logger (Logger): The logger of the quarantine.

    Notes:
        - ``qa.quarantine-after`` is Proposed and not read from ``harness.yaml``: these constants stand for it.
    """

    FLAKY_RUNS: ClassVar[int] = 2
    WINDOW_RUNS: ClassVar[int] = 5

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the quarantine.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def quarantined(self, history: Sequence[bool]) -> bool:
        """Tell whether a script is quarantined.

        Args:
            history (Sequence[bool]): The runs, oldest first, where ``True`` means the script was flaky.

        Returns:
            bool: ``True`` when the last runs of the window hold at least the flaky runs that quarantine.
        """
        flaky = sum(1 for run in history[-self.WINDOW_RUNS :] if run)
        quarantined = flaky >= self.FLAKY_RUNS
        if quarantined:
            self.logger.warning("The script was flaky in %d of the last %d runs.", flaky, self.WINDOW_RUNS)
        else:
            self.logger.debug("The script was flaky in %d of the last %d runs.", flaky, self.WINDOW_RUNS)
        return quarantined
