from __future__ import annotations

# Standard library imports
import asyncio
import os
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.qa.commit.environment.environment import BuildEnvironment
from hscaffold.model.module.qa.commit.environment.exception import SEInvalidBuildEnvironmentException
from hscaffold.module.qa.runner.exception import SEQaRunnerEnvironmentFailed


class BuildEnvironmentProcess(AsyncRunnable):
    """The ``build-environment`` command of one commit, which keeps its test environment up until ``close``.

    Attributes:
        START_TIMEOUT_S (ClassVar[float]): The default time limit to print the accepted line, in seconds.
        STOP_TIMEOUT_S (ClassVar[float]): How long a terminated or killed process is waited for, in seconds.
        POLL_INTERVAL_S (ClassVar[float]): How often the exit of the process is looked for, in seconds.
        CHUNK_B (ClassVar[int]): The size of one drained read, in bytes.
        COMMIT_VARIABLE (ClassVar[str]): The environment variable that also carries the commit.
        command (List[str]): The command, without the commit.
        commit (str): The commit the environment is built from.
        folder (Path): The working folder of the command, the project.
        start_timeout_s (float): The time limit to print the accepted line, in seconds.
        environment (Optional[BuildEnvironment]): The environment the command printed, ``None`` until then.
        exit_code (Optional[int]): The exit code of the process once ``close`` saw it ended.
        process (Optional[asyncio.subprocess.Process]): The child process, ``None`` until started.
        drain (Optional[asyncio.Task[None]]): The task that reads the output after the accepted line.
        logger (Logger): The logger of the process.

    Notes:
        - Only the process started here is stopped: a command that starts others must stop them when terminated.
    """

    START_TIMEOUT_S: ClassVar[float] = 600.0
    STOP_TIMEOUT_S: ClassVar[float] = 30.0
    POLL_INTERVAL_S: ClassVar[float] = 0.1
    CHUNK_B: ClassVar[int] = 65536
    COMMIT_VARIABLE: ClassVar[str] = "HSCAFFOLD_COMMIT"

    def __init__(
        self,
        command: Sequence[str],
        commit: str,
        folder: Path,
        start_timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the process, not yet started.

        Args:
            command (Sequence[str]): The command, without the commit.
            commit (str): The commit to build.
            folder (Path): The working folder of the command.
            start_timeout_s (Optional[float]): The time limit to print the accepted line, ``None`` for the default.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.command: List[str] = list(command)
        self.commit = commit
        self.folder = folder
        self.start_timeout_s = self.START_TIMEOUT_S if start_timeout_s is None else start_timeout_s
        self.environment: Optional[BuildEnvironment] = None
        self.exit_code: Optional[int] = None
        self.process: Optional[asyncio.subprocess.Process] = None
        self.drain: Optional[asyncio.Task[None]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _accepted(self, line: bytes) -> Optional[BuildEnvironment]:
        """Read one line of the output as a test environment.

        Args:
            line (bytes): The line.

        Returns:
            Optional[BuildEnvironment]: The environment, or ``None`` when the line is noise.

        Notes:
            - Runs for every event: the count of noise lines is logged by ``_read_environment``.
        """
        try:
            return BuildEnvironment.model_validate_json(line)
        except (ValidationError, SEInvalidBuildEnvironmentException):
            return None

    async def _read_environment(
        self, process: asyncio.subprocess.Process, output: asyncio.StreamReader
    ) -> Optional[BuildEnvironment]:
        """Read the output line by line until the accepted line.

        Args:
            process (asyncio.subprocess.Process): The child process.
            output (asyncio.StreamReader): Its standard output.

        Returns:
            Optional[BuildEnvironment]: The environment, or ``None`` when the output or the process ended without one.

        Notes:
            - An exited process whose output stays open, held by a process it started, counts as ended once silent.
        """
        noise_count = 0
        found: Optional[BuildEnvironment] = None
        while found is None:
            try:
                line = await asyncio.wait_for(output.readline(), self.POLL_INTERVAL_S)
            except TimeoutError:
                if process.returncode is None:
                    continue
                break
            except ValueError:
                noise_count += 1
                continue
            if not line:
                break
            found = self._accepted(line)
            noise_count += 1 if found is None else 0
        self.logger.debug("Skipped %d lines of noise.", noise_count)
        return found

    async def _drain(self, output: asyncio.StreamReader) -> None:
        """Discard the output, so that the process never blocks on a full pipe.

        Args:
            output (asyncio.StreamReader): The standard output of the process.
        """
        drained_b = 0
        while True:
            data = await output.read(self.CHUNK_B)
            if not data:
                break
            drained_b += len(data)
        self.logger.debug("The output ended after %d more bytes.", drained_b)

    async def _wait_for_exit(self, process: asyncio.subprocess.Process) -> None:
        """Wait until the process has exited, whether or not its output is still held open.

        Args:
            process (asyncio.subprocess.Process): The child process.
        """
        while process.returncode is None:
            await asyncio.sleep(self.POLL_INTERVAL_S)
        self.logger.debug("The command exited with code %d.", process.returncode)

    async def _stop(self, process: asyncio.subprocess.Process) -> None:
        """Terminate the process, then kill it when it does not exit in time.

        Args:
            process (asyncio.subprocess.Process): The child process, still running.
        """
        try:
            process.terminate()
            await asyncio.wait_for(self._wait_for_exit(process), self.STOP_TIMEOUT_S)
        except ProcessLookupError:
            self.logger.debug("The command had already exited.")
        except TimeoutError:
            self.logger.warning("The command did not stop in %.0f s, killing it.", self.STOP_TIMEOUT_S)
            process.kill()
        try:
            await asyncio.wait_for(self._wait_for_exit(process), self.STOP_TIMEOUT_S)
        except TimeoutError:
            self.logger.warning("The command is still running after it was killed.")

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Start the command and wait for the line that gives the test environment.

        Raises:
            SEQaRunnerEnvironmentFailed: If the command cannot start, ends without an accepted line, or does not print
                one within ``start_timeout_s``.
        """
        try:
            process = await asyncio.create_subprocess_exec(
                *self.command,
                self.commit,
                cwd=self.folder,
                env={**os.environ, self.COMMIT_VARIABLE: self.commit},
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
            )
        except OSError as error:
            self.logger.error("Cannot start the build-environment command: %s.", type(error).__name__)
            raise SEQaRunnerEnvironmentFailed(
                "The build-environment command cannot start.",
                "Check qa.build-environment in harness.yaml.",
            ) from error
        self.process = process
        output = process.stdout
        assert output is not None
        self.logger.info("Started the build-environment command for commit %s.", self.commit)
        try:
            found = await asyncio.wait_for(self._read_environment(process, output), self.start_timeout_s)
        except TimeoutError as error:
            await self.close()
            self.logger.error("No accepted line within %.0f s.", self.start_timeout_s)
            raise SEQaRunnerEnvironmentFailed(
                f"The build-environment command printed no accepted line in {self.start_timeout_s:.0f} s.",
                "Make it print the address and the build sooner.",
            ) from error
        if found is None:
            await self.close()
            self.logger.error("The command ended with no accepted line, exit code %s.", self.exit_code)
            raise SEQaRunnerEnvironmentFailed(
                "The build-environment command ended with no accepted address and build.",
                "Make it print one JSON line with the address and the build.",
            )
        self.environment = found
        self.drain = asyncio.create_task(self._drain(output))
        self.logger.info("The test environment of build %s is up.", found.build)

    async def run(self) -> None:
        """Do nothing more: the environment serves until ``close``."""
        self.logger.debug("The test environment serves until it is closed.")

    async def close(self) -> None:
        """Stop the command, record its exit code and end the drain, safely at any point."""
        if self.process is not None:
            if self.process.returncode is None:
                await self._stop(self.process)
            self.exit_code = self.process.returncode
        if self.drain is not None:
            self.drain.cancel()
            await asyncio.gather(self.drain, return_exceptions=True)
            self.drain = None
        self.logger.debug("Closed the build environment, exit code %s.", self.exit_code)
