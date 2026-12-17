from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class ToolVersionProbe(AsyncRunnable):
    """One run of an AI coding tool's executable with the option that prints its version.

    Attributes:
        executable (str): The resolved executable of the tool.
        option (str): The option that prints the version, such as ``--version``.
        timeout_s (float): The time allowed to read the version, in seconds.
        version (Optional[str]): The version read, ``None`` until ``run()`` reads one, or when it reads none.
        process (Optional[asyncio.subprocess.Process]): The process, ``None`` until ``run()`` starts it.
        logger (Logger): Logger instance.

    Notes:
        - The version is the first non-empty line of the standard output, then of the error output, stripped.
        - **A failure is no error**: a non-zero exit code, a timeout or a process that cannot start leaves
          ``version`` at ``None``, with a warning.
        - One probe is one run: build a new one through ``ToolVersionProbeFactory`` for each run.
        - The output is never written to a log line.
    """

    def __init__(self, executable: str, option: str, timeout_s: float, logger: Optional[Logger] = None) -> None:
        """Create the probe, not started yet.

        Args:
            executable (str): The resolved executable of the tool.
            option (str): The option that prints the version.
            timeout_s (float): The time allowed to read the version, in seconds.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.executable = executable
        self.option = option
        self.timeout_s = timeout_s
        self.version: Optional[str] = None
        self.process: Optional[asyncio.subprocess.Process] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _name(self) -> str:
        """Give the name of the executable, without its folder.

        Returns:
            str: The last part of the executable's path.
        """
        return Path(self.executable).name

    def _first_line(self, stdout: str, stderr: str) -> Optional[str]:
        """Find the first non-empty line of the output, then of the error output.

        Args:
            stdout (str): The standard output of the tool.
            stderr (str): The error output of the tool.

        Returns:
            Optional[str]: The line, stripped, or ``None`` when both are empty.
        """
        for text in (stdout, stderr):
            for line in text.splitlines():
                if line.strip():
                    return line.strip()
        self.logger.warning("%s gave no version.", self._name())
        return None

    async def _start(self) -> Optional[asyncio.subprocess.Process]:
        """Start the executable with the version option.

        Returns:
            Optional[asyncio.subprocess.Process]: The process, or ``None`` when it cannot be started.
        """
        self.logger.debug("Reading the version of %s.", self._name())
        try:
            return await asyncio.create_subprocess_exec(
                self.executable,
                self.option,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except OSError as error:
            self.logger.warning("The version of %s cannot be read: %s.", self._name(), type(error).__name__)
            return None

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Forget any version read before, as each run reads its own."""
        self.version = None
        self.logger.debug("Probing the version of %s.", self._name())

    async def run(self) -> None:
        """Run the executable with the version option and keep the version it prints."""
        self.process = await self._start()
        if self.process is None:
            return
        try:
            stdout, stderr = await asyncio.wait_for(self.process.communicate(), self.timeout_s)
        except TimeoutError:
            self.logger.warning("%s gave no version within %s seconds.", self._name(), self.timeout_s)
            return
        exit_code = await self.process.wait()
        if exit_code != 0:
            self.logger.warning("%s exited with code %d when asked its version.", self._name(), exit_code)
            return
        self.version = self._first_line(
            stdout.decode("utf-8", errors="replace"), stderr.decode("utf-8", errors="replace")
        )
        self.logger.info("Read the version of %s.", self._name())

    async def close(self) -> None:
        """Kill the process if it is still running, and wait for it."""
        process = self.process
        if process is None or process.returncode is not None:
            return
        self.logger.warning("Killing the version probe of %s.", self._name())
        try:
            process.kill()
        except ProcessLookupError:
            self.logger.debug("The version probe of %s had already ended.", self._name())
        await process.wait()
