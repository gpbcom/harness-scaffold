from __future__ import annotations

# Standard library imports
import subprocess
import time
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple, Union

# First-party imports
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.contender.command import PlannedCommand
from tests.e2e.benchmark.step.result import MeasuredStep


class StepRunner:
    """The runner of one planned command of a contender in its sample project.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The default time a command may run, in seconds.
        TIMEOUT_EXIT (ClassVar[int]): The exit code of a command that outlasted its timeout.
        MISSING_EXIT (ClassVar[int]): The exit code of a program that is not found.
        environment (Dict[str, str]): The environment of every command.
        values (Dict[str, str]): The value of each placeholder of the arguments.
        usage (UsageLog): The usage log the agent's wrapper appends to.
        timeout_s (int): The time a command may run, in seconds.
    """

    TIMEOUT_S: ClassVar[int] = 3600
    TIMEOUT_EXIT: ClassVar[int] = 124
    MISSING_EXIT: ClassVar[int] = 127

    def __init__(
        self,
        environment: Dict[str, str],
        values: Dict[str, str],
        usage: UsageLog,
        timeout_s: Optional[int] = None,
    ) -> None:
        """Keep what every command of a run shares.

        Args:
            environment (Dict[str, str]): The environment of every command.
            values (Dict[str, str]): The value of each placeholder of the arguments.
            usage (UsageLog): The usage log the agent's wrapper appends to.
            timeout_s (Optional[int]): The time a command may run, in seconds, ``TIMEOUT_S`` when ``None``.
        """
        self.environment = environment
        self.values = values
        self.usage = usage
        self.timeout_s = self.TIMEOUT_S if timeout_s is None else timeout_s

    ############################
    # Internal Helpers Methods #
    ############################

    def _text(self, output: Union[bytes, str, None]) -> str:
        """Read the partial output of a command that timed out, which stays in bytes even in text mode.

        Args:
            output (Union[bytes, str, None]): The output so far.

        Returns:
            str: The text, empty when there is none.
        """
        if isinstance(output, bytes):
            return output.decode("utf-8", errors="replace").replace("\r\n", "\n")
        return output or ""

    def _execute(self, arguments: List[str], project: Path) -> Tuple[int, str]:
        """Run one program in the project, its input closed.

        Args:
            arguments (List[str]): The program then its arguments.
            project (Path): The folder the program runs in.

        Returns:
            Tuple[int, str]: The exit code, and the standard output then the standard error.
        """
        try:
            completed = subprocess.run(
                arguments,
                cwd=project,
                env=self.environment,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
                timeout=self.timeout_s,
            )
        except subprocess.TimeoutExpired as error:
            return self.TIMEOUT_EXIT, self._text(error.stdout) + self._text(error.stderr)
        except FileNotFoundError as error:
            return self.MISSING_EXIT, str(error)
        return completed.returncode, completed.stdout + completed.stderr

    ############################
    # Publicly Exposed Methods #
    ############################

    def arguments(self, command: PlannedCommand) -> List[str]:
        """Replace the placeholders of a command's arguments.

        Args:
            command (PlannedCommand): The command.

        Returns:
            List[str]: The arguments, each ``{name}`` replaced by its value.

        Raises:
            ValueError: When a placeholder has no value.
        """
        try:
            return [argument.format_map(self.values) for argument in command.arguments]
        except KeyError as error:
            raise ValueError(f"The placeholder {error.args[0]!r} has no value.") from error

    def run(self, contender: str, sample: str, command: PlannedCommand, project: Path) -> MeasuredStep:
        """Run one command of a contender and measure it.

        Args:
            contender (str): The contender.
            sample (str): The sample project's name.
            command (PlannedCommand): The command of one step.
            project (Path): The folder of the sample project.

        Returns:
            MeasuredStep: The exit code, time, usage and output of the command.

        Raises:
            ValueError: When a placeholder has no value, or a usage line cannot be read.
        """
        arguments = self.arguments(command)
        mark = self.usage.mark()
        start_s = time.monotonic()
        exit_code, output = self._execute(arguments, project)
        time_s = time.monotonic() - start_s
        input_tokens, output_tokens, cost_usd = self.usage.since(mark) if command.kind == "agent" else (0, 0, 0.0)
        return MeasuredStep(
            contender,
            sample,
            command.step,
            exit_code,
            time_s,
            input_tokens,
            output_tokens,
            cost_usd,
            command.interventions,
            output,
        )
