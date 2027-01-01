from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class PackagingProcess(AsyncRunnable):
    """The child process of a packaging step, its two outputs kept apart.

    Attributes:
        arguments (List[str]): The program and its arguments, as the process is started.
        output (str): The decoded standard output, empty until ``run()`` has finished.
        error_output (str): The decoded standard error, empty until ``run()`` has finished.
        exit_code (Optional[int]): The exit code, ``None`` until ``run()`` has finished.
        process (Optional[asyncio.subprocess.Process]): The process, ``None`` until ``run()`` starts it.
        logger (Logger): Logger instance.

    Notes:
        - The process is started with ``asyncio.create_subprocess_exec``, never through a shell.
        - It inherits the environment and the standard input of its caller.
        - One process is one run: build a new one through ``PackagingProcessFactory`` for each run.
        - A non-zero exit code raises nothing: the code and both outputs are kept.
        - **The outputs are never written to a log line.**
        - The caller bounds it with ``asyncio.wait_for(process.execute(), timeout_s)``.
        - It imports only the standard library and the runnables, since the installer runs before the engine is
          installed.
    """

    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None:
        """Create the process, not started yet.

        Args:
            arguments (List[str]): The program and its arguments.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments: List[str] = list(arguments)
        self.output = ""
        self.error_output = ""
        self.exit_code: Optional[int] = None
        self.process: Optional[asyncio.subprocess.Process] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Acquire nothing: the process is started by ``run()``."""
        self.logger.debug("Preparing a process of %s.", self.arguments[0])

    async def run(self) -> None:
        """Start the process, wait for it and keep its exit code and its two outputs.

        Raises:
            OSError: When the process cannot be started.
        """
        self.logger.debug("Starting a process of %s.", self.arguments[0])
        try:
            self.process = await asyncio.create_subprocess_exec(
                *self.arguments,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except OSError as error:
            self.logger.error("Cannot start the process: %s.", type(error).__name__)
            raise
        captured_output, captured_error_output = await self.process.communicate()
        self.output = captured_output.decode("utf-8", errors="replace")
        self.error_output = captured_error_output.decode("utf-8", errors="replace")
        self.exit_code = await self.process.wait()
        if self.exit_code == 0:
            self.logger.info("The process ended with exit code 0.")
        else:
            self.logger.warning("The process ended with exit code %d.", self.exit_code)

    async def close(self) -> None:
        """Kill the process if it is still running, and wait for it."""
        process = self.process
        if process is None:
            return
        if process.returncode is None:
            self.logger.warning("Killing the process.")
            try:
                process.kill()
            except ProcessLookupError:
                self.logger.debug("The process had already ended.")
            await process.wait()
