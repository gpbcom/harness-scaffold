from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class MachineProbe(AsyncRunnable):
    """One short program the machine check runs, such as ``git --version``, with its exit code and its output.

    Attributes:
        arguments (List[str]): The executable and its arguments.
        timeout_s (float): The seconds the program may take.
        exit_code (Optional[int]): The exit code, ``None`` until the program ends, or when it cannot start or times
            out.
        output (str): The standard output, stripped, empty until the program ends.
        process (Optional[asyncio.subprocess.Process]): The process, ``None`` until ``run`` starts it.
        logger (Logger): Logger instance.

    Notes:
        - The program runs on a list of arguments, never through a shell, and reads no input.
        - **A program that cannot start or times out raises nothing**: ``exit_code`` stays ``None``, and the check
          reads it as missing.
        - The output is never written to a log line.
    """

    def __init__(self, argv: List[str], timeout_s: float, logger: Optional[Logger] = None) -> None:
        """Create the probe, not started yet.

        Args:
            argv (List[str]): The executable and its arguments.
            timeout_s (float): The seconds the program may take.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.arguments = list(argv)
        self.timeout_s = timeout_s
        self.exit_code: Optional[int] = None
        self.output = ""
        self.process: Optional[asyncio.subprocess.Process] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Forget the outcome of an earlier run."""
        self.exit_code = None
        self.output = ""
        self.logger.debug("Probing with %s.", self.arguments[:1])

    async def run(self) -> None:
        """Start the program, wait for it and keep its exit code and its output."""
        try:
            self.process = await asyncio.create_subprocess_exec(
                *self.arguments,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except OSError as error:
            self.logger.warning("The probe %s cannot start: %s.", self.arguments[:1], type(error).__name__)
            return
        try:
            captured, _ = await asyncio.wait_for(self.process.communicate(), self.timeout_s)
        except TimeoutError:
            self.logger.warning("The probe %s took more than %s seconds.", self.arguments[:1], self.timeout_s)
            return
        self.exit_code = self.process.returncode
        self.output = captured.decode("utf-8", errors="replace").strip()
        self.logger.info("The probe %s ended with exit code %s.", self.arguments[:1], self.exit_code)

    async def close(self) -> None:
        """Kill the program if it still runs, and wait for it."""
        process = self.process
        if process is None or process.returncode is not None:
            self.logger.debug("The probe has no process left to stop.")
            return
        self.logger.warning("Killing the probe %s.", self.arguments[:1])
        try:
            process.kill()
        except ProcessLookupError:
            self.logger.debug("The probe %s ended before it was killed.", self.arguments[:1])
        await process.wait()
