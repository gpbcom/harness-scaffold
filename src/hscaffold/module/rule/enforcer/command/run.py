from __future__ import annotations

# Standard library imports
import asyncio
import os
import shutil
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.engine.orchestrator.run.command.result.result import FixedCommandResult
from hscaffold.module.rule.exception import SERuleEnforcerRunError


class EnforcerCommandRun(AsyncRunnable):
    """One run of a command enforcer's tool on one file, never through a shell.

    Attributes:
        arguments (List[str]): The executable and its arguments.
        cwd (Path): The folder the tool runs in.
        environment (Dict[str, str]): The variables added to the environment of the tool.
        result (Optional[FixedCommandResult]): The outcome, set once ``run()`` has finished.
        process (Optional[asyncio.subprocess.Process]): The process, ``None`` until ``run()`` starts it.
        executable (Optional[str]): The resolved executable, ``None`` until ``initialize()`` finds it.
        logger (Logger): Logger instance.

    Notes:
        - The process is started with ``asyncio.create_subprocess_exec`` on an argument list.
        - A non-zero exit code raises nothing: the result keeps the code and the standard output.
        - Standard error is read and dropped.
        - **The output and the values of the environment are never written to a log line.**
    """

    def __init__(
        self,
        arguments: List[str],
        cwd: Path,
        environment: Dict[str, str],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run, not started yet.

        Args:
            arguments (List[str]): The executable and its arguments.
            cwd (Path): The folder the tool runs in.
            environment (Dict[str, str]): The variables added to the current environment.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments = list(arguments)
        self.cwd = cwd
        self.environment = dict(environment)
        self.result: Optional[FixedCommandResult] = None
        self.process: Optional[asyncio.subprocess.Process] = None
        self.executable: Optional[str] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check that the tool can be started.

        Raises:
            SERuleEnforcerRunError: When there is no argument, cwd is no folder or the executable cannot be found.
        """
        self.logger.debug("Checking the enforcer command in %s.", self.cwd)
        if not self.arguments:
            cause = "The enforcer command has no argument."
            self.logger.error("Cannot start the enforcer command: %s", cause)
            raise SERuleEnforcerRunError(cause, "Give the executable as the first word of the command line.")
        if not self.cwd.is_dir():
            cause = f"The folder {self.cwd} does not exist."
            self.logger.error("Cannot start the enforcer command: %s", cause)
            raise SERuleEnforcerRunError(cause, "Run the enforcer in an existing folder.")
        executable = shutil.which(self.arguments[0])
        if executable is None:
            cause = f"The executable {self.arguments[0]} cannot be found."
            self.logger.error("Cannot start the enforcer command: %s", cause)
            raise SERuleEnforcerRunError(cause, "Install it, or give the path of an executable file.")
        self.executable = executable
        self.logger.debug("Resolved the enforcer command to %s.", executable)

    async def run(self) -> None:
        """Start the tool, wait for it and keep its exit code and its standard output.

        Raises:
            SERuleEnforcerRunError: When the process cannot be started.
        """
        executable = self.executable if self.executable else self.arguments[0]
        environment = dict(os.environ)
        environment.update(self.environment)
        self.logger.debug("Starting %s.", executable)
        try:
            self.process = await asyncio.create_subprocess_exec(
                executable,
                *self.arguments[1:],
                cwd=self.cwd,
                env=environment,
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except OSError as error:
            cause = f"Cannot start {self.arguments[0]}: {type(error).__name__}."
            self.logger.error("Cannot start the enforcer command: %s", cause)
            raise SERuleEnforcerRunError(
                cause,
                "Check that the file is executable and that you may run it.",
            ) from error
        captured, _ = await self.process.communicate()
        exit_code = await self.process.wait()
        output = captured.decode("utf-8", errors="replace")
        self.result = FixedCommandResult(argv=self.arguments, exit_code=exit_code, output=output)
        if exit_code == 0:
            self.logger.info("The enforcer command %s ended with exit code 0.", self.arguments[0])
        else:
            self.logger.warning("The enforcer command %s ended with exit code %d.", self.arguments[0], exit_code)

    async def close(self) -> None:
        """Kill the process if it is still running, and wait for it."""
        process = self.process
        if process is None:
            return
        if process.returncode is None:
            self.logger.warning("Killing the enforcer command %s.", self.arguments[0])
            try:
                process.kill()
            except ProcessLookupError:
                self.logger.debug("The enforcer command %s had already ended.", self.arguments[0])
            await process.wait()
