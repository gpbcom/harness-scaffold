from __future__ import annotations

# Standard library imports
import re
import subprocess
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes


class CheckRunner:
    """The run of the required checks of a work contract, keeping their command, exit code and evidence.

    Attributes:
        CANNOT_RUN_EXIT_CODES (Tuple[int, ...]): The exit codes of a shell that could not run the command.
        logger (Logger): Logger instance.

    Notes:
        - The exit code decides, never a reading of the output (UC-F25-34, steps 2 and 3, error flows 2e and 2f).
        **A check that cannot run is ``blocked``, never ``passed``**: an exit code of 126 or 127, a timeout or an
        operating system error.
    """

    CANNOT_RUN_EXIT_CODES: ClassVar[Tuple[int, ...]] = (126, 127)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the runner.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _result_of(
        self, check: Dict[str, str], exit_code: Optional[int], evidence: Path, status: str, reason: str
    ) -> JsonTypes.Object:
        """Return the result record of one check.

        Args:
            check (Dict[str, str]): The check, with its ``name`` and ``command``.
            exit_code (Optional[int]): The exit code, or ``None`` when the command did not finish.
            evidence (Path): The log of the run.
            status (str): ``passed``, ``failed`` or ``blocked``.
            reason (str): Why, empty for a passed check.

        Returns:
            JsonTypes.Object: The result.
        """
        return {
            "name": check["name"],
            "command": check["command"],
            "exit_code": exit_code,
            "evidence": str(evidence),
            "status": status,
            "reason": reason,
        }

    def _run_check(self, cwd: Path, check: Dict[str, str], evidence: Path, timeout_s: int) -> JsonTypes.Object:
        """Run one check with bash, writing its standard output and standard error together to the evidence.

        Args:
            cwd (Path): The folder the check runs in.
            check (Dict[str, str]): The check.
            evidence (Path): The log of the run.
            timeout_s (int): The longest the check may run, in seconds.

        Returns:
            JsonTypes.Object: The result.
        """
        try:
            with evidence.open("w", encoding="utf-8") as log:
                completed = subprocess.run(
                    ["bash", "-c", check["command"]],
                    cwd=cwd,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    timeout=timeout_s,
                    check=False,
                )
        except subprocess.TimeoutExpired:
            self.logger.warning("The check %s ran longer than %d seconds.", check["name"], timeout_s)
            return self._result_of(check, None, evidence, "blocked", f"The check ran longer than {timeout_s} seconds.")
        except OSError as error:
            self.logger.warning("The check %s could not start.", check["name"])
            return self._result_of(
                check, None, evidence, "blocked", f"The check could not start: {type(error).__name__}."
            )
        code = completed.returncode
        if code == 0:
            return self._result_of(check, code, evidence, "passed", "")
        if code in self.CANNOT_RUN_EXIT_CODES:
            return self._result_of(check, code, evidence, "blocked", f"The command could not run (exit code {code}).")
        return self._result_of(check, code, evidence, "failed", f"The command exited with code {code}.")

    ############################
    # Publicly Exposed Methods #
    ############################

    def slug(self, name: str) -> str:
        """Return a file name made of lowercase letters, digits and dashes for a check name.

        Args:
            name (str): The name of the check.

        Returns:
            str: The slug, ``check`` when the name holds no letter or digit.
        """
        text = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        if not text:
            self.logger.debug("The check name holds no letter or digit: its slug is check.")
            return "check"
        return text

    def run_checks(
        self, cwd: Path, checks: List[Dict[str, str]], evidence_dir: Path, timeout_s: int
    ) -> List[JsonTypes.Object]:
        """Run every check in order, even after a failure, and return their results.

        Args:
            cwd (Path): The folder the checks run in.
            checks (List[Dict[str, str]]): The required checks, each with a ``name`` and a ``command``.
            evidence_dir (Path): The folder of the logs.
            timeout_s (int): The longest each check may run, in seconds.

        Returns:
            List[JsonTypes.Object]: One result per check.
        """
        evidence_dir.mkdir(parents=True, exist_ok=True)
        results: List[JsonTypes.Object] = []
        used: Dict[str, int] = {}
        for check in checks:
            base = self.slug(check["name"])
            used[base] = used.get(base, 0) + 1
            name = base if used[base] == 1 else f"{base}-{used[base]}"
            results.append(self._run_check(cwd, check, evidence_dir / f"{name}.log", timeout_s))
        self.logger.info("Ran %d checks.", len(results))
        return results
