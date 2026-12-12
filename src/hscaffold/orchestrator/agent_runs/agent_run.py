from __future__ import annotations

# Standard library imports
import os
import signal
import subprocess
import sys
from datetime import UTC, datetime
from logging import Logger, getLogger
from typing import ClassVar, FrozenSet, List, Optional, Tuple

# First-party imports
from hscaffold.adapters.ai.ai_tool import AiToolAdapter
from hscaffold.models.agent_runs.enums import AgentStatus
from hscaffold.models.agent_runs.outputs.output import AgentOutput
from hscaffold.models.agent_runs.requests.request import AgentRequest
from hscaffold.models.agent_runs.results.result import AgentResult
from hscaffold.models.ai_adapters.enums import AdapterCapability
from hscaffold.models.ai_adapters.exceptions import (
    SEAdapterHeadlessUnavailable,
    SEAdapterOutputUnreadable,
    SEAdapterTierUnknown,
)
from hscaffold.models.ai_adapters.headless_commands.headless_command import HeadlessCommand
from hscaffold.models.ai_adapters.lacks.lack import Lack
from hscaffold.orchestrator.agent_runs.exceptions import (
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)


class AgentRunner:
    """Run one agent through the adapter of an AI coding tool.

    Attributes:
        RUN_CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities whose lack a run reports.
        STATUS_KEY (ClassVar[str]): The key of a structured answer that holds the run's status.
        adapter (AiToolAdapter): The adapter of the tool.
        logger (Logger): The logger of the class.
    """

    RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT}
    )
    STATUS_KEY: ClassVar[str] = "status"

    def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None:
        """Create the runner.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agents.
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        self.adapter = adapter
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(self, request: AgentRequest, cause: str, action: str) -> SEAgentUnavailable:
        """Log and build the error of a run that cannot start.

        Args:
            request (AgentRequest): The request of the run.
            cause (str): The cause of the error.
            action (str): The fix.

        Returns:
            SEAgentUnavailable: The error, ready to be raised.
        """
        self.logger.error("Agent run of %s cannot start: %s", request.task_id, cause)
        return SEAgentUnavailable(request.task_id, self.adapter.DISPLAY_NAME, cause, action)

    def _check_available(self, request: AgentRequest) -> None:
        """Check that the tool is installed and has a headless mode.

        Args:
            request (AgentRequest): The request of the run.

        Raises:
            SEAgentUnavailable: When the tool is missing or has no headless mode.
        """
        name = self.adapter.DISPLAY_NAME
        availability = self.adapter.check_available()
        self.logger.debug("Checked %s: installed %s.", self.adapter.ID, availability.installed)
        if not availability.installed:
            raise self._unsupported(
                request,
                f"The {name} executable {self.adapter.executable} was not found.",
                f"Install {name} and sign in.",
            )
        if not availability.headless:
            raise self._unsupported(
                request,
                f"{name} has no headless mode.",
                f"Use an AI coding tool that runs without a person, or update {name}.",
            )

    def _run_lacks(self) -> List[Lack]:
        """Return the lacks of the adapter that matter to a run, each logged at warning.

        Returns:
            List[Lack]: The lacks of the run capabilities.
        """
        lacks = [lack for lack in self.adapter.lacks() if lack.capability in self.RUN_CAPABILITIES]
        for lack in lacks:
            self.logger.warning("Adapter %s lacks %s.", self.adapter.ID, lack.capability.value)
        return lacks

    def _command(self, request: AgentRequest) -> HeadlessCommand:
        """Ask the adapter for the headless command of the request.

        Args:
            request (AgentRequest): The request of the run.

        Returns:
            HeadlessCommand: The command to start.

        Raises:
            SEAgentUnavailable: When the adapter has no headless mode or cannot map the tier.
        """
        try:
            return self.adapter.headless_command(request)
        except (SEAdapterHeadlessUnavailable, SEAdapterTierUnknown) as error:
            raise self._unsupported(request, error.cause, error.action) from error

    def _start(self, request: AgentRequest, command: HeadlessCommand) -> subprocess.Popen[str]:
        """Start the command in its own process group.

        Args:
            request (AgentRequest): The request of the run.
            command (HeadlessCommand): The command to start.

        Returns:
            subprocess.Popen[str]: The started process.

        Raises:
            SEAgentUnavailable: When the process cannot be started.
        """
        environment = dict(os.environ)
        environment.update(command.environment)
        self.logger.debug("Starting the agent of %s in %s.", request.task_id, command.working_folder)
        try:
            if sys.platform == "win32":
                return subprocess.Popen(
                    command.arguments,
                    cwd=command.working_folder,
                    env=environment,
                    stdin=subprocess.PIPE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    encoding="utf-8",
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                )
            return subprocess.Popen(
                command.arguments,
                cwd=command.working_folder,
                env=environment,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                start_new_session=True,
            )
        except OSError as error:
            name = self.adapter.DISPLAY_NAME
            raise self._unsupported(
                request,
                f"The {name} process could not be started ({type(error).__name__}).",
                f"Check that {name} is installed and that its executable can be run.",
            ) from error

    def _stop(self, process: subprocess.Popen[str]) -> None:
        """Kill the process group of a run and reap the process.

        Args:
            process (subprocess.Popen[str]): The process to stop.

        Notes:
            - **On Windows the whole process tree is killed with ``taskkill /F /T``**, because a process group
              does not let one kill a tree and an npm shim leaves a grandchild that holds the pipes open.
            - On the other systems the process group of the new session is killed.
        """
        if sys.platform == "win32":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(process.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=False,
            )
            process.kill()
        else:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                self.logger.debug("The process group of %d had already ended.", process.pid)
        process.communicate()
        self.logger.debug("The process group of %d was stopped.", process.pid)

    def _communicate(
        self, request: AgentRequest, command: HeadlessCommand, process: subprocess.Popen[str]
    ) -> Tuple[str, str]:
        """Send the standard input and wait for the answer within the timeout.

        Args:
            request (AgentRequest): The request of the run.
            command (HeadlessCommand): The command that was started.
            process (subprocess.Popen[str]): The started process.

        Returns:
            Tuple[str, str]: The standard output and the error output.

        Raises:
            SEAgentTimeout: When the agent ran past the timeout of the request.
        """
        try:
            stdout, stderr = process.communicate(input=command.stdin_text, timeout=request.timeout_s)
        except subprocess.TimeoutExpired as error:
            self._stop(process)
            name = self.adapter.DISPLAY_NAME
            cause = f"{name} ran past its timeout of {request.timeout_s} seconds."
            self.logger.error("Agent run of %s timed out after %d seconds.", request.task_id, request.timeout_s)
            raise SEAgentTimeout(
                request.task_id, name, cause, "Raise the timeout of the task or split the task."
            ) from error
        return stdout, stderr

    def _read(self, request: AgentRequest, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the answer back with the adapter.

        Args:
            request (AgentRequest): The request of the run.
            stdout (str): The standard output of the tool.
            stderr (str): The error output of the tool.
            exit_code (int): The exit code of the tool.

        Returns:
            AgentOutput: The answer.

        Raises:
            SEAgentOutputUnreadable: When the answer cannot be read.
        """
        try:
            return self.adapter.read_output(stdout, stderr, exit_code)
        except SEAdapterOutputUnreadable as error:
            self.logger.error(
                "Agent run of %s gave no readable answer: exit code %d, %d and %d characters.",
                request.task_id,
                exit_code,
                len(stdout),
                len(stderr),
            )
            raise SEAgentOutputUnreadable(
                request.task_id, self.adapter.DISPLAY_NAME, error.cause, error.action
            ) from error

    def _status_of(self, output: AgentOutput) -> AgentStatus:
        """Read the status of a structured answer.

        Args:
            output (AgentOutput): The answer.

        Returns:
            AgentStatus: The status it holds, ``AgentStatus.DONE`` when it holds none.
        """
        if output.result is not None:
            raw = output.result.get(self.STATUS_KEY)
            if isinstance(raw, str) and raw in {status.value for status in AgentStatus}:
                return AgentStatus(raw)
        self.logger.debug("The answer holds no status, so the run is done.")
        return AgentStatus.DONE

    ############################
    # Publicly Exposed Methods #
    ############################

    def run_agent(self, request: AgentRequest) -> AgentResult:
        """Run one agent through the adapter and return what it did.

        Args:
            request (AgentRequest): The request of the run.

        Returns:
            AgentResult: The status, the output and the lacks of the run.

        Raises:
            SEAgentUnavailable: When the tool is missing, has no headless mode or cannot map the tier.
            SEAgentTimeout: When the agent ran past the timeout of the request.
            SEAgentOutputUnreadable: When the answer cannot be read.
        """
        self._check_available(request)
        lacks = self._run_lacks()
        command = self._command(request)
        started = datetime.now(UTC)
        process = self._start(request, command)
        stdout, stderr = self._communicate(request, command, process)
        output = self._read(request, stdout, stderr, process.returncode)
        status = self._status_of(output)
        result = AgentResult(
            task_id=request.task_id,
            status=status,
            output=output,
            started=started,
            ended=datetime.now(UTC),
            lacks=lacks,
        )
        self.logger.info("Agent run of %s ended as %s with %s.", request.task_id, status.value, self.adapter.ID)
        return result
