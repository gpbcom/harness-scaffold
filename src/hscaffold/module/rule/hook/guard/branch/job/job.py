from __future__ import annotations

# Standard library imports
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class BranchSyncJob(AsyncRunnable):
    """Start the command that synchronises the local branches, and leave it running.

    Attributes:
        command (Sequence[str]): The program and its arguments.
        cwd (Path): The folder the command runs in.
        started (bool): Whether the command was started.
        logger (Logger): The logger of the job.

    Notes:
        - The process is started with ``subprocess.Popen``, not asyncio's, since closing the event loop would stop
          the child.
        - **Only the program's name is logged**, never an argument.
    """

    def __init__(self, command: Sequence[str], cwd: Path, logger: Optional[Logger] = None) -> None:
        """Create the job.

        Args:
            command (Sequence[str]): The program and its arguments.
            cwd (Path): The folder the command runs in.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        super().__init__()
        self.command = command
        self.cwd = cwd
        self.started: bool = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _detach_options(self) -> Dict[str, int]:
        """Find the options that detach the child from this process.

        Returns:
            Dict[str, int]: The ``creationflags`` on Windows, else ``start_new_session``.
        """
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        if flags:
            self.logger.debug("Detaching the child with creation flags.")
            return {"creationflags": flags}
        self.logger.debug("Detaching the child in a new session.")
        return {"start_new_session": 1}

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check nothing and start nothing."""

    async def run(self) -> None:
        """Start the command, detached, and do not wait for it."""
        name = Path(self.command[0]).name if self.command else ""
        options = self._detach_options()
        try:
            subprocess.Popen(
                list(self.command),
                cwd=self.cwd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=options.get("creationflags", 0),
                start_new_session=bool(options.get("start_new_session", 0)),
            )
        except OSError as error:
            self.logger.warning("Could not start %s: %s.", name, type(error).__name__)
            return
        self.started = True
        self.logger.info("Started %s in the background.", name)

    async def close(self) -> None:
        """Release nothing: the child is never stopped."""
