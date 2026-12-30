from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# Third-party imports
import psutil


class SessionProbe:
    """Tell whether the session process of a run is alive, without ever signalling it.

    Attributes:
        logger (Logger): The logger of the probe.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the probe.

        Args:
            logger (Optional[Logger]): The logger of the probe.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def alive(self, pid: Optional[int]) -> bool:
        """Tell whether a process is alive.

        Args:
            pid (Optional[int]): The id of the session process, or ``None`` when the run has none.

        Returns:
            bool: ``True`` when the process exists and is not a zombie.

        Notes:
            - **No signal is ever sent:** ``os.kill(pid, 0)`` ends the process on Windows.
        """
        if pid is None:
            self.logger.debug("The run has no session process.")
            return False
        try:
            alive = psutil.pid_exists(pid) and psutil.Process(pid).status() != psutil.STATUS_ZOMBIE
        except psutil.NoSuchProcess as error:
            self.logger.debug("Session process %d is gone (%s).", pid, type(error).__name__)
            return False
        except psutil.AccessDenied as error:
            self.logger.warning(
                "Session process %d is taken as alive: its status is refused (%s).", pid, type(error).__name__
            )
            return True
        self.logger.debug("Session process %d is alive: %s.", pid, alive)
        return alive
