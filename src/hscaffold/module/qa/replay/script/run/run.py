from __future__ import annotations

# Standard library imports
import asyncio
import json
import os
import signal
import sys
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Sequence

# Third-party imports
from pydantic import ValidationError

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.qa.judge.attempt.attempt import ScriptAttempt
from hscaffold.model.module.qa.judge.attempt.exception import SEInvalidScriptAttemptException
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.replay.exception import SEReplayScriptUnreadable


class ScriptPlayRun(AsyncRunnable):
    """One play of the script of one scenario, in a child process (UC-F8-06, step 5 and alternative flow 4).

    Attributes:
        TIMEOUT_S (ClassVar[float]): The default time a play may take.
        TARGET_VARIABLE (ClassVar[str]): The variable that gives the script its target.
        CLOCK_VARIABLE (ClassVar[str]): The variable that gives the script the clock of the scenario.
        FIXTURES_VARIABLE (ClassVar[str]): The variable that lists the fixtures of the scenario.
        EVIDENCE_VARIABLE (ClassVar[str]): The variable that names the folder of the evidence.
        script (Path): The Python file of the scenario.
        scenario (QaScenario): The scenario played.
        folder (Path): The evidence folder, which is the working folder of the script.
        target (Optional[str]): The test environment, when given.
        hidden (Sequence[str]): The names of the variables the script never sees.
        interpreter (str): The interpreter that runs the script.
        timeout_s (float): The time the play may take.
        process (Optional[asyncio.subprocess.Process]): The child process, once started.
        finished (bool): Whether the process ended and its output was read whole.
        attempt (Optional[ScriptAttempt]): What the play gave, once run.
        exit_code (Optional[int]): The exit code of the script, once run.
        logger (Logger): Logger instance.

    Notes:
        - **Never logs the output of the script or a value of the environment**, only sizes and the exit code.
        - **The child is not isolated**: it runs as this user, with this machine's files and network. Only the hidden
          variables are removed.
        - On POSIX the script starts a session of its own, so that ``close`` also kills the processes it started.
    """

    TIMEOUT_S: ClassVar[float] = 600.0
    TARGET_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_TARGET"
    CLOCK_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_CLOCK"
    FIXTURES_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_FIXTURES"
    EVIDENCE_VARIABLE: ClassVar[str] = "HSCAFFOLD_QA_EVIDENCE"

    def __init__(
        self,
        script: Path,
        scenario: QaScenario,
        folder: Path,
        target: Optional[str] = None,
        hidden: Sequence[str] = (),
        interpreter: Optional[str] = None,
        timeout_s: Optional[float] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the play.

        Args:
            script (Path): The Python file of the scenario.
            scenario (QaScenario): The scenario played.
            folder (Path): The evidence folder.
            target (Optional[str]): The test environment, not told to the script by default.
            hidden (Sequence[str]): The names of the variables removed from the environment of the script.
            interpreter (Optional[str]): The interpreter, the one of this process by default.
            timeout_s (Optional[float]): The time the play may take, ``TIMEOUT_S`` by default.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.script = script
        self.scenario = scenario
        self.folder = folder
        self.target = target
        self.hidden = hidden
        self.interpreter = interpreter if interpreter else sys.executable
        self.timeout_s = self.TIMEOUT_S if timeout_s is None else timeout_s
        self.process: Optional[asyncio.subprocess.Process] = None
        self.finished = False
        self.attempt: Optional[ScriptAttempt] = None
        self.exit_code: Optional[int] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _environment(self) -> Dict[str, str]:
        """Give the environment of the script, without the hidden names and with those of the scenario.

        Returns:
            Dict[str, str]: The variables of the child process.
        """
        environment = {name: value for name, value in os.environ.items() if name not in self.hidden}
        if self.target is not None:
            environment[self.TARGET_VARIABLE] = self.target
        if self.scenario.clock is not None:
            environment[self.CLOCK_VARIABLE] = self.scenario.clock.isoformat()
        environment[self.FIXTURES_VARIABLE] = ",".join(self.scenario.fixtures)
        environment[self.EVIDENCE_VARIABLE] = str(self.folder.absolute())
        self.logger.debug("Built an environment of %d variables.", len(environment))
        return environment

    def _unreadable(self, reason: str) -> SEReplayScriptUnreadable:
        """Give the error of a play that cannot be read.

        Args:
            reason (str): The sentence that says why, without any output of the script.

        Returns:
            SEReplayScriptUnreadable: The error.
        """
        return SEReplayScriptUnreadable(
            f"Cannot read the play of the script {self.script}: {reason}",
            "Make the script end in time with its attempt as a JSON object on its last line.",
        )

    def _read_attempt(self, output: bytes) -> ScriptAttempt:
        """Read the attempt from the last non-empty line of the standard output.

        Args:
            output (bytes): The standard output of the script.

        Returns:
            ScriptAttempt: The validated attempt of the scenario.

        Raises:
            SEReplayScriptUnreadable: If there is no line, no valid attempt, or one of another scenario.
        """
        lines = [line for line in output.decode("utf-8", errors="replace").splitlines() if line.strip()]
        self.logger.debug("The script printed %d lines.", len(lines))
        if not lines:
            self.logger.error("The script of %s printed nothing.", self.scenario.id)
            raise self._unreadable("It printed nothing.")
        try:
            attempt = ScriptAttempt.model_validate(json.loads(lines[-1]))
        except (ValueError, RecursionError, ValidationError, SEInvalidScriptAttemptException) as error:
            self.logger.error("The last line of %s is no attempt: %s.", self.scenario.id, type(error).__name__)
            raise self._unreadable(f"Its last line is no attempt ({type(error).__name__}).") from error
        if attempt.scenario != self.scenario.id:
            self.logger.error("The attempt of %s belongs to another scenario.", self.scenario.id)
            raise self._unreadable("Its attempt belongs to another scenario.")
        return attempt

    async def _start(self) -> asyncio.subprocess.Process:
        """Start the script without a shell, in the evidence folder.

        Returns:
            asyncio.subprocess.Process: The started process.

        Raises:
            SEReplayScriptUnreadable: If the process cannot be started.
        """
        self.logger.debug("Starting the script of %s.", self.scenario.id)
        try:
            return await asyncio.create_subprocess_exec(
                self.interpreter,
                str(self.script.absolute()),
                cwd=self.folder,
                env=self._environment(),
                stdin=asyncio.subprocess.DEVNULL,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                start_new_session=sys.platform != "win32",
            )
        except OSError as error:
            self.logger.error("The script of %s cannot start: %s.", self.scenario.id, type(error).__name__)
            raise self._unreadable(f"It could not be started ({type(error).__name__}).") from error

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Create the evidence folder."""
        self.folder.mkdir(parents=True, exist_ok=True)
        self.logger.debug("Created the evidence folder %s.", self.folder)

    async def run(self) -> None:
        """Play the script once and read its attempt.

        Raises:
            SEReplayScriptUnreadable: If the script cannot be started, runs past its timeout, or ends without a
                valid attempt of the scenario.
        """
        started_s = time.monotonic()
        self.process = await self._start()
        try:
            output, errors = await asyncio.wait_for(self.process.communicate(), timeout=self.timeout_s)
        except TimeoutError as error:
            self.logger.error("The script of %s ran past %s seconds.", self.scenario.id, self.timeout_s)
            raise self._unreadable(f"It ran past its timeout of {self.timeout_s} seconds.") from error
        self.finished = True
        self.exit_code = self.process.returncode
        self.logger.debug(
            "The script ended with %s, %d bytes of output and %d bytes of errors.",
            self.exit_code,
            len(output),
            len(errors),
        )
        self.attempt = self._read_attempt(output)
        duration_ms = int((time.monotonic() - started_s) * 1000)
        self.logger.info("Played %s with exit code %s in %d ms.", self.scenario.id, self.exit_code, duration_ms)

    async def close(self) -> None:
        """Kill the script if it still runs, with what it started, and reap it."""
        if self.process is None or self.finished:
            self.logger.debug("No script is left running.")
            return
        try:
            if sys.platform == "win32":
                self.process.kill()
            else:
                os.killpg(self.process.pid, signal.SIGKILL)
        except ProcessLookupError:
            self.logger.debug("The script had already ended.")
        await self.process.wait()
        self.finished = True
        self.logger.debug("Stopped the script of %s.", self.scenario.id)
