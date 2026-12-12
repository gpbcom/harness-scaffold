from __future__ import annotations

# Standard library imports
import shutil
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.model.fixed.command.result.result import FixedCommandResult
from hscaffold.orchestrator.exception import SEFixedCommandUnstartable
from hscaffold.runnable.runnable import Runnable


class FixedCommand(Runnable):
    """One fixed command the engine runs itself, with no agent and no shell, its exit code deciding.

    Attributes:
        arguments (List[str]): The executable and its arguments, exposed as ``argv``.
        cwd (Path): The folder the command runs in.
        result (Optional[FixedCommandResult]): The outcome, set once ``run()`` has finished.
        process (Optional[subprocess.Popen[bytes]]): The process, ``None`` until ``run()`` starts it.
        executable (Optional[str]): The resolved executable, ``None`` until ``initialize()`` finds it.
        logger (Logger): Logger instance.

    Notes:
        - ``argv`` is a property over ``arguments``, because no source file may read an attribute named ``argv``.
        - The process is started on an argument list, never through a shell.
        - A non-zero exit code raises nothing: the result is ``FAILED`` and keeps the code and the output.
        - The output is never written to a log line.
    """

    def __init__(self, argv: List[str], cwd: Path, logger: Optional[Logger] = None) -> None:
        """Create the command, not started yet.

        Args:
            argv (List[str]): The executable and its arguments.
            cwd (Path): The folder the command runs in.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments = list(argv)
        self.cwd = cwd
        self.result: Optional[FixedCommandResult] = None
        self.process: Optional[subprocess.Popen[bytes]] = None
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

    def initialize(self) -> None:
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

    def run(self) -> None:
        """Start the command, wait for it and keep its exit code and its output.

        Raises:
            SEFixedCommandUnstartable: When the process cannot be started.
        """
        executable = self.executable if self.executable else self.arguments[0]
        self.logger.debug("Starting %s.", executable)
        try:
            self.process = subprocess.Popen(
                [executable, *self.arguments[1:]],
                shell=False,
                cwd=self.cwd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
        except OSError as error:
            cause = f"Cannot start {self.arguments[0]}: {type(error).__name__}."
            self.logger.error("Cannot start the fixed command: %s", cause)
            raise SEFixedCommandUnstartable(
                cause,
                "Check that the file is executable and that you may run it.",
            ) from error
        captured, _ = self.process.communicate()
        exit_code = self.process.returncode
        output = captured.decode("utf-8", errors="replace")
        self.result = FixedCommandResult(argv=self.arguments, exit_code=exit_code, output=output)
        if exit_code == 0:
            self.logger.info("The fixed command %s ended with exit code 0.", self.arguments[0])
        else:
            self.logger.warning("The fixed command %s ended with exit code %d.", self.arguments[0], exit_code)

    def close(self) -> None:
        """Kill the process if it is still running, and wait for it."""
        process = self.process
        if process is None:
            return
        if process.poll() is None:
            self.logger.warning("Killing the fixed command %s.", self.arguments[0])
            process.kill()
            process.wait()
