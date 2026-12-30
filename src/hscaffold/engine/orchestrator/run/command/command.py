from __future__ import annotations

# Standard library imports
import asyncio
import os
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Mapping, Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.run.command.exception import SEFixedCommandUnstartable
from hscaffold.model.engine.orchestrator.run.command.result.result import FixedCommandResult


class FixedCommand(AsyncRunnable):
    """One fixed command the engine runs itself, with no agent and no shell, its exit code deciding.

    Attributes:
        arguments (List[str]): The executable and its arguments, exposed as ``argv``.
        cwd (Path): The folder the command runs in.
        environment (Optional[Dict[str, str]]): Variables added to the engine's environment, ``None`` for none.
        result (Optional[FixedCommandResult]): The outcome, set once ``run()`` has finished.
        process (Optional[asyncio.subprocess.Process]): The process, ``None`` until ``run()`` starts it.
        executable (Optional[str]): The resolved executable, ``None`` until ``initialize()`` finds it.
        logger (Logger): Logger instance.

    Notes:
        - ``argv`` is a property over ``arguments``, because no source file may read an attribute named ``argv``.
        - The process is started with ``asyncio.create_subprocess_exec`` on an argument list, never through a shell.
        - One command is one run: build a new one through ``FixedCommandFactory`` for each run.
        - A non-zero exit code raises nothing: the result is ``FAILED`` and keeps the code and the output.
        - Neither the output nor the value of a variable is ever written to a log line.
        - The executable is looked up on the ``PATH`` of the engine, not on one given in ``environment``.
    """

    def __init__(
        self,
        argv: List[str],
        cwd: Path,
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command, not started yet.

        Args:
            argv (List[str]): The executable and its arguments.
            cwd (Path): The folder the command runs in.
            environment (Optional[Mapping[str, str]]): Variables set on top of the engine's environment for the
                process. The process inherits the engine's environment unchanged when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments = list(argv)
        self.cwd = cwd
        self.environment = None if environment is None else dict(environment)
        self.result: Optional[FixedCommandResult] = None
        self.process: Optional[asyncio.subprocess.Process] = None
        self.executable: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def argv(self) -> List[str]:
        """Return the executable and its arguments.

        Returns:
            List[str]: The argument list of the command.
        """
        return self.arguments

    async def initialize(self) -> None:
        """Check that the command can be started.

        Raises:
            SEFixedCommandUnstartable: When argv is empty,
                cwd is no folder or argv[0] is no executable.
        """
        self.logger.debug("Checking the fixed command in %s.", self.cwd)
        if not self.arguments:
            cause = "The fixed command has no argument."
            self.logger.error("Cannot start the fixed command: %s", cause)
            raise SEFixedCommandUnstartable(cause, "Give the executable as the first argument.")
        if not self.cwd.is_dir():
            cause = f"The folder {self.cwd} does not exist."
            self.logger.error("Cannot start the fixed command: %s", cause)
            raise SEFixedCommandUnstartable(cause, "Run the command in an existing folder.")
        executable = shutil.which(self.arguments[0], path=None)
        if executable is None:
            cause = f"The executable {self.arguments[0]} cannot be found."
            self.logger.error("Cannot start the fixed command: %s", cause)
            raise SEFixedCommandUnstartable(cause, "Install it, or give the path of an executable file.")
        self.executable = executable
        self.logger.debug("Resolved the fixed command to %s.", executable)

    async def run(self) -> None:
        """Start the command, wait for it and keep its exit code and its output.

        Raises:
            SEFixedCommandUnstartable: When the process cannot be started.
        """
        executable = self.executable if self.executable else self.arguments[0]
        self.logger.debug("Starting %s.", executable)
        environment = None if self.environment is None else {**os.environ, **self.environment}
        try:
            self.process = await asyncio.create_subprocess_exec(
                executable,
                *self.arguments[1:],
                cwd=self.cwd,
                env=environment,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.STDOUT,
            )
        except OSError as error:
            cause = f"Cannot start {self.arguments[0]}: {type(error).__name__}."
            self.logger.error("Cannot start the fixed command: %s", cause)
            raise SEFixedCommandUnstartable(
                cause,
                "Check that the file is executable and that you may run it.",
            ) from error
        captured, _ = await self.process.communicate()
        exit_code = await self.process.wait()
        output = captured.decode("utf-8", errors="replace")
        self.result = FixedCommandResult(argv=self.arguments, exit_code=exit_code, output=output)
        if exit_code == 0:
            self.logger.info("The fixed command %s ended with exit code 0.", self.arguments[0])
        else:
            self.logger.warning("The fixed command %s ended with exit code %d.", self.arguments[0], exit_code)

    async def close(self) -> None:
        """Kill the process if it is still running, and wait for it."""
        process = self.process
        if process is None:
            return
        if process.returncode is None:
            self.logger.warning("Killing the fixed command %s.", self.arguments[0])
            try:
                process.kill()
            except ProcessLookupError:
                self.logger.debug("The fixed command %s had already ended.", self.arguments[0])
            await process.wait()
