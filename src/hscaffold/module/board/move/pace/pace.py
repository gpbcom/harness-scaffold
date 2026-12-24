from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from time import monotonic, sleep
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.board.move.exception import SEBoardMovePaceInvalid


class WritePace:
    """Space the extra card writes of a move so that they stay under a write limit (BR-F6-07).

    Attributes:
        WRITES_PER_MINUTE_MIN (ClassVar[int]): The lowest write limit that can be given.
        MINUTE_S (ClassVar[float]): The length of a minute, in seconds.
        writes_per_minute (Optional[int]): The limit given, ``None`` for no limit.
        interval_s (float): The least time between two writes, ``0.0`` with no limit.
        last_write_s (Optional[float]): The monotonic time of the previous write, ``None`` before the first.
        logger (Logger): Logger instance.

    Notes:
        - The pace is not configurable: only the code that builds it gives a limit.
        - No write is dropped, each one only waits for its turn.
    """

    WRITES_PER_MINUTE_MIN: ClassVar[int] = 1
    MINUTE_S: ClassVar[float] = 60.0

    def __init__(self, writes_per_minute: Optional[int] = None, logger: Optional[Logger] = None) -> None:
        """Create the pace.

        Args:
            writes_per_minute (Optional[int]): The most writes in a minute, no limit when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.

        Raises:
            SEBoardMovePaceInvalid: When the limit is not a whole number of at least one.
        """
        self.logger = logger if logger else getLogger(__name__)
        if writes_per_minute is not None and (
            isinstance(writes_per_minute, bool)
            or not isinstance(writes_per_minute, int)
            or writes_per_minute < self.WRITES_PER_MINUTE_MIN
        ):
            self.logger.error("Refused a write pace of %r writes per minute.", writes_per_minute)
            raise SEBoardMovePaceInvalid(
                f"Invalid writes_per_minute: {writes_per_minute!r}.",  # noqa: E501
                f"Must be a whole number of at least {self.WRITES_PER_MINUTE_MIN}.",
            )
        self.writes_per_minute = writes_per_minute
        self.interval_s = 0.0 if writes_per_minute is None else self.MINUTE_S / writes_per_minute
        self.last_write_s: Optional[float] = None

    ############################
    # Publicly Exposed Methods #
    ############################

    def wait(self) -> float:
        """Wait until the next write is allowed, and count it.

        Returns:
            float: The seconds slept, ``0.0`` when the write did not have to wait.
        """
        waited_s = 0.0
        if self.last_write_s is not None:
            waited_s = max(0.0, self.last_write_s + self.interval_s - monotonic())
        if waited_s > 0.0:
            self.logger.debug("Waiting %.3f s before the next card write.", waited_s)
            sleep(waited_s)
        self.last_write_s = monotonic()
        return waited_s
