from __future__ import annotations

# Standard library imports
import asyncio
import os
import signal
import subprocess
import sys
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional
from urllib.parse import urlsplit

# First-party imports
from hscaffold.core.http.exception import SEHttpError
from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.core.http.request.exception import SEInvalidHttpRequestException
from hscaffold.model.core.http.request.request import HttpRequest
from hscaffold.module.adoption.screen.exception import SEScreenStartError, SEScreenStartTimeoutError


class RunningApplication(AsyncRunnable):
    """The application of a project, started by its command and stopped with all its child processes.

    Attributes:
        OUTPUT_LINES (ClassVar[int]): The number of output lines kept.
        POLL_INTERVAL_MS (ClassVar[int]): The time between two requests to the address.
        STOP_TIMEOUT_S (ClassVar[int]): The time the processes have to end before they are killed.
        DRAIN_TIMEOUT_S (ClassVar[int]): The time left to read the output once the processes are stopped.
        READ_BYTES (ClassVar[int]): The most read from the output at once, and the longest line kept whole.
        command (str): The start command, run through the system's shell.
        base_url (str): The address that answers once the application is up.
        folder (Path): The working folder of the command.
        start_timeout_s (int): The time the address has to answer.
        output (List[str]): The last ``OUTPUT_LINES`` lines the command printed, stdout and stderr merged.
        answered (bool): Whether the address answered.
        killed (bool): Whether ``close`` had to kill the processes after ``STOP_TIMEOUT_S``.
        pid (Optional[int]): The process identifier of the shell, ``None`` until it is started.
        process (Optional[asyncio.subprocess.Process]): The shell's process, ``None`` before the start and after
            ``close``.
        reader (Optional[asyncio.Task[None]]): The task that reads the output.
        logger (Logger): Logger instance.

    Notes:
        - One application is one run: build a new one through ``RunningApplicationFactory`` for each run.
        - **The command gets its own process group, so that ``close`` reaches every child.**
        - Nothing is written in ``folder``, and neither the output nor an environment value is logged.
    """

    OUTPUT_LINES: ClassVar[int] = 20
    POLL_INTERVAL_MS: ClassVar[int] = 250
    STOP_TIMEOUT_S: ClassVar[int] = 10
    DRAIN_TIMEOUT_S: ClassVar[int] = 1
    READ_BYTES: ClassVar[int] = 4096

    def __init__(
        self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None
    ) -> None:
        """Create the application, not started yet.

        Args:
            command (str): The start command.
            base_url (str): The address that answers once the application is up.
            folder (Path): The working folder of the command.
            start_timeout_s (int): The time the address has to answer.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.command = command
        self.base_url = base_url
        self.folder = folder
        self.start_timeout_s = start_timeout_s
        self.output: List[str] = []
        self.answered = False
        self.killed = False
        self.pid: Optional[int] = None
        self.process: Optional[asyncio.subprocess.Process] = None
        self.reader: Optional[asyncio.Task[None]] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _keep(self, line: bytes) -> None:
        """Keep one line of the output, dropping the oldest ones.

        Args:
            line (bytes): The line, without its line feed.

        Notes:
            - Runs for every event: the start and the stop of the application are logged.
        """
        self.output.append(line.decode("utf-8", errors="replace").rstrip("\r"))
        del self.output[: -self.OUTPUT_LINES]

    def _signal_group(self, group: int, number: int) -> bool:
        """Send a signal to a process group, on POSIX.

        Args:
            group (int): The identifier of the group.
            number (int): The signal, ``0`` to only ask whether the group exists.

        Returns:
            bool: Whether the group still has a process.

        Notes:
            - Runs for every event: the stop of the application is logged by ``close``.
        """
        if sys.platform != "win32":
            try:
                os.killpg(group, number)
            except ProcessLookupError:
                return False
            except PermissionError:
                return True
        return True

    async def _spawn(self) -> asyncio.subprocess.Process:
        """Start the command through the system's shell, in a process group of its own.

        Returns:
            asyncio.subprocess.Process: The process of the shell.
        """
        self.logger.info("Starting the application with %s in %s.", self.command, self.folder)
        if sys.platform == "win32":
            return await asyncio.create_subprocess_shell(
                self.command,
                cwd=self.folder,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
            )
        return await asyncio.create_subprocess_shell(
            self.command,
            cwd=self.folder,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
            start_new_session=True,
        )

    async def _collect(self, stream: asyncio.StreamReader) -> None:
        """Read the output until it closes, keeping its last lines.

        Args:
            stream (asyncio.StreamReader): The merged output of the command.
        """
        pending = b""
        try:
            while True:
                chunk = await stream.read(self.READ_BYTES)
                if not chunk:
                    break
                lines = (pending + chunk).split(b"\n")
                pending = lines.pop()
                if len(pending) > self.READ_BYTES:
                    lines.append(pending)
                    pending = b""
                for line in lines:
                    self._keep(line)
        finally:
            if pending:
                self._keep(pending)
            self.logger.debug("Stopped reading the output of the application.")

    async def _probe(self, timeout_s: float) -> bool:
        """Send one HTTP GET to the address.

        Args:
            timeout_s (float): The time the request may take.

        Returns:
            bool: Whether an HTTP answer came back, whatever its status.

        Notes:
            - The exchange follows no redirect and reads no proxy variable, so the status is the application's own.
            - A port of 0, or one that is no port, is no answer, and nothing is sent.
            - The exchange is never given more than the longest timeout a request may have.
            - Runs for every event: the answer or the time-out is logged by ``initialize``.
        """
        try:
            address = urlsplit(self.base_url)
            if address.scheme not in ("http", "https") or address.hostname is None or address.port == 0:
                return False
            exchange = HttpExchangeFactory(
                "GET", self.base_url, timeout_s=min(timeout_s, HttpRequest.TIMEOUT_S_MAX), trust_env=False
            ).create()
            await exchange.execute()
        except (SEHttpError, SEInvalidHttpRequestException, ValueError):
            return False
        return True

    async def _answers(self, timeout_s: float) -> bool:
        """Ask the address once.

        Args:
            timeout_s (float): The time left to answer.

        Returns:
            bool: Whether the address answered in time.

        Notes:
            - Runs for every event: the answer or the time-out is logged by ``initialize``.
        """
        try:
            return await asyncio.wait_for(self._probe(timeout_s), timeout_s)
        except TimeoutError:
            return False

    async def _stop_group(self, process: asyncio.subprocess.Process) -> None:
        """Ask the process group to end, and kill what is left after ``STOP_TIMEOUT_S``, on POSIX.

        Args:
            process (asyncio.subprocess.Process): The process of the shell, leader of the group.

        Notes:
            - The group is signalled even when the shell has ended, as its children may still run.
            - **The group is killed as well when the wait is cancelled.**
        """
        if sys.platform != "win32":
            self._signal_group(process.pid, signal.SIGTERM)
            deadline = time.monotonic() + self.STOP_TIMEOUT_S
            try:
                while self._signal_group(process.pid, 0) and time.monotonic() < deadline:
                    await asyncio.sleep(0.05)
            finally:
                if self._signal_group(process.pid, 0):
                    self.killed = True
                    self.logger.warning("Killing the application after %d s.", self.STOP_TIMEOUT_S)
                    self._signal_group(process.pid, signal.SIGKILL)
            self.logger.debug("Signalled the process group %d.", process.pid)

    async def _stop_tree(self, process: asyncio.subprocess.Process) -> None:
        """Stop the shell and every child of it, then wait for the shell.

        Args:
            process (asyncio.subprocess.Process): The process of the shell.
        """
        if sys.platform == "win32":
            try:
                killer = await asyncio.create_subprocess_exec(
                    "taskkill",
                    "/T",
                    "/F",
                    "/PID",
                    str(process.pid),
                    stdout=asyncio.subprocess.DEVNULL,
                    stderr=asyncio.subprocess.DEVNULL,
                )
                await asyncio.wait_for(killer.wait(), self.STOP_TIMEOUT_S)
            except (OSError, TimeoutError) as error:
                self.logger.warning("Cannot run taskkill: %s.", type(error).__name__)
        else:
            await self._stop_group(process)
        try:
            await asyncio.wait_for(process.wait(), self.STOP_TIMEOUT_S)
        except TimeoutError:
            self.logger.warning("The application did not end within %d s.", self.STOP_TIMEOUT_S)
            if process.returncode is None:
                self.killed = True
                process.kill()
        self.logger.info("Stopped the application.")

    async def _release_reader(self) -> None:
        """Let the reader take the rest of the output, then end it."""
        reader, self.reader = self.reader, None
        if reader is None:
            return
        done, _ = await asyncio.wait({reader}, timeout=self.DRAIN_TIMEOUT_S)
        if not done:
            self.logger.warning("The output of the application is still open.")
            reader.cancel()
            await asyncio.wait({reader})
        elif reader.exception() is not None:
            self.logger.warning("Cannot read the output: %s.", type(reader.exception()).__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Start the application and wait until its address answers.

        Raises:
            SEScreenStartError: When the command cannot be started, or ends before the address answers.
            SEScreenStartTimeoutError: When the address does not answer within ``start_timeout_s``.
        """
        try:
            process = await self._spawn()
        except OSError as error:
            self.logger.error("Cannot start the application: %s.", type(error).__name__)
            raise SEScreenStartError(
                f"The start command {self.command!r} cannot be started in {self.folder}.",
                "Check gui.adopt.start-command and the project's folder.",
            ) from error
        self.process = process
        self.pid = process.pid
        if process.stdout is not None:
            self.reader = asyncio.create_task(self._collect(process.stdout))
        deadline = time.monotonic() + self.start_timeout_s
        remaining = float(self.start_timeout_s)
        while remaining > 0:
            if await self._answers(remaining):
                self.answered = True
                self.logger.info("The application answers at %s.", self.base_url)
                return
            if process.returncode is not None:
                await self.close()
                self.logger.error("The start command ended with exit code %d.", process.returncode)
                raise SEScreenStartError(
                    f"The start command {self.command!r} ended before {self.base_url} answered.",
                    "Read its output, then correct gui.adopt.start-command or gui.adopt.base-url.",
                )
            await asyncio.sleep(max(0.0, min(self.POLL_INTERVAL_MS / 1000, deadline - time.monotonic())))
            remaining = deadline - time.monotonic()
        await self.close()
        self.logger.error("The application did not answer within %d s.", self.start_timeout_s)
        raise SEScreenStartTimeoutError(
            f"The start command {self.command!r} did not answer at {self.base_url} in {self.start_timeout_s} s.",
            "Check gui.adopt.base-url, or raise gui.adopt.start-timeout-s.",
        )

    async def run(self) -> None:
        """Wait until the application's process ends."""
        if self.process is None:
            self.logger.debug("No application is running.")
            return
        code = await self.process.wait()
        self.logger.info("The application ended with exit code %d.", code)

    async def close(self) -> None:
        """Stop the application and every child of it.

        Notes:
            - It never raises, and does nothing before the start or a second time.
        """
        process, self.process = self.process, None
        if process is None:
            self.logger.debug("No application to stop.")
            return
        try:
            await self._stop_tree(process)
            await self._release_reader()
        except Exception as error:
            self.logger.warning("Cannot stop the application cleanly: %s.", type(error).__name__)
