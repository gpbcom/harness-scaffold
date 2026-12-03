from __future__ import annotations

# Standard library imports
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.reports.progress.models.exceptions import SEReportSourceFailed


class ReportCommands:
    """Runs the commands the progress report reads (``git``, ``gh``, ``docker``), each bounded in time (TKT-9).

    Attributes:
        TIMEOUT_S (int): The seconds a command may take before the report gives up on it.
        logger (Logger): Logger instance.

    Notes:
        A command that is missing, fails or takes too long raises ``SEReportSourceFailed``: the section that asked
        prints one ⚠️ line, and the rest of the report still prints.
    """

    TIMEOUT_S: ClassVar[int] = 30

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the runner.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def output(self, args: List[str], cwd: Optional[Path] = None, any_exit: bool = False) -> str:
        """Return what a command prints.

        Args:
            args (List[str]): The command and its arguments.
            cwd (Optional[Path]): The folder to run it in.
            any_exit (bool): Whether a non-zero exit still gives its output (``gh pr checks`` exits 8 while a check
                is pending).

        Returns:
            str: Its standard output.

        Raises:
            SEReportSourceFailed: When the command is missing, fails or runs out of time.
        """
        try:
            result = subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=False, timeout=self.TIMEOUT_S)
        except FileNotFoundError as error:
            self.logger.error("%s is not installed.", args[0])
            raise SEReportSourceFailed(f"{args[0]} is not installed.") from error
        except subprocess.TimeoutExpired as error:
            self.logger.error("%s gave no answer in %d s.", " ".join(args[:3]), self.TIMEOUT_S)
            raise SEReportSourceFailed(f"{' '.join(args[:3])} gave no answer in {self.TIMEOUT_S} s.") from error
        if result.returncode != 0 and not any_exit:
            reason = (result.stderr.strip().splitlines() or ["no message"])[-1][:120]
            self.logger.error("%s exited %d.", " ".join(args[:3]), result.returncode)
            raise SEReportSourceFailed(f"{' '.join(args[:3])} exited {result.returncode}: {reason}")
        return result.stdout
