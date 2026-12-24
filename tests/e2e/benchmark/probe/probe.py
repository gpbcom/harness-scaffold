from __future__ import annotations

# Standard library imports
import os
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.contender.command import PlannedCommand
from tests.e2e.benchmark.step.step import StepRunner


class ProbeRunner:
    """The runner of the commands that prove a check on a sample project.

    Attributes:
        TIMEOUT_S (ClassVar[int]): The time each command may run, in seconds.
        environment (Dict[str, str]): The environment of every command.
        steps (StepRunner): The step runner whose placeholder replacement the probes share.
    """

    TIMEOUT_S: ClassVar[int] = 600

    def __init__(self, environment: Dict[str, str], values: Dict[str, str]) -> None:
        """Keep what every probe of a run shares.

        Args:
            environment (Dict[str, str]): The environment of every command.
            values (Dict[str, str]): The value of each placeholder of the arguments.
        """
        self.environment = environment
        self.steps = StepRunner(environment, values, UsageLog(Path(os.devnull)))

    ############################
    # Internal Helpers Methods #
    ############################

    def _output(self, arguments: List[str], project: Path) -> Optional[str]:
        """Run one command of a probe, its input closed.

        Args:
            arguments (List[str]): The program then its arguments.
            project (Path): The folder the program runs in.

        Returns:
            Optional[str]: The standard output, ``None`` when the command fails, times out or is not found.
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
                timeout=self.TIMEOUT_S,
            )
        except (subprocess.TimeoutExpired, FileNotFoundError):
            return None
        return completed.stdout if completed.returncode == 0 else None

    def _number(self, output: str) -> float:
        """Read the number a passing probe ends with.

        Args:
            output (str): The standard output of the last command.

        Returns:
            float: The number of the last non-empty line, 1.0 when that line is not one.
        """
        lines = [line.strip() for line in output.splitlines() if line.strip()]
        try:
            return float(lines[-1]) if lines else 1.0
        except ValueError:
            return 1.0

    ############################
    # Publicly Exposed Methods #
    ############################

    def value(self, commands: Sequence[Sequence[str]], project: Path) -> float:
        """Run the commands of a probe in order and read its value.

        Args:
            commands (Sequence[Sequence[str]]): The commands, each a program then its arguments.
            project (Path): The folder of the sample project.

        Returns:
            float: 0.0 when there is no command or one fails, else the last number the last command printed, or 1.0.

        Raises:
            ValueError: When a placeholder has no value.
        """
        output: Optional[str] = None
        for command in commands:
            planned = PlannedCommand("probe", "command", list(command), 0)
            output = self._output(self.steps.arguments(planned), project)
            if output is None:
                break
        return 0.0 if output is None else self._number(output)
