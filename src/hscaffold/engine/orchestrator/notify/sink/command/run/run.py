from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class CommandSinkRun(AsyncRunnable):
    """One run of the program of a command sink, waited for at most a timeout.

    Attributes:
        arguments (List[str]): The program and its arguments.
        timeout_s (float): The most the program is waited for, in seconds.
        process (Optional[asyncio.subprocess.Process]): The process, ``None`` until the program starts.
        exit_code (Optional[int]): The exit code, ``None`` until the program ends, and on a timeout.
        timed_out (bool): Whether the program was killed because it outlasted the timeout.
        logger (Logger): Logger of the run.

    Notes:
        - The program is started on an argument list, never through a shell, and its output is discarded.
        - **The arguments are never logged, since one may be a secret.**
    """

    def __init__(self, arguments: List[str], timeout_s: float, logger: Optional[Logger] = None) -> None:
        """Create the run.

        Args:
            arguments (List[str]): The program and its arguments.
            timeout_s (float): The most the program is waited for, in seconds.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.arguments = arguments
        self.timeout_s = timeout_s
        self.process: Optional[asyncio.subprocess.Process] = None
        self.exit_code: Optional[int] = None
        self.timed_out = False
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Acquire nothing: the program is started by ``run``."""

    async def run(self) -> None:
        """Start the program, wait for it and keep its exit code, killing it at the timeout.

        Raises:
            OSError: If the program cannot be started.
        """
        self.logger.debug("Starting the program of a command sink.")
        self.process = await asyncio.create_subprocess_exec(
            *self.arguments,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL,
        )
        try:
            self.exit_code = await asyncio.wait_for(self.process.wait(), self.timeout_s)
        except TimeoutError:
            self.timed_out = True
            self.logger.warning("The program of a command sink outlasted %s s.", self.timeout_s)
            await self.close()
            return
        self.logger.info("The program of a command sink ended with exit code %d.", self.exit_code)

    async def close(self) -> None:
        """Kill the program if it is still running, and wait for it."""
        process = self.process
        if process is None or process.returncode is not None:
            return
        self.logger.warning("Killing the program of a command sink.")
        try:
            process.kill()
        except ProcessLookupError:
            self.logger.debug("The program of a command sink had already ended.")
        await process.wait()
