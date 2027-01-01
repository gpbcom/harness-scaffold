from __future__ import annotations

# Standard library imports
import asyncio
import os
import signal
import subprocess
import sys
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional, Tuple
from uuid import uuid4

# First-party imports
from hscaffold.core.exception import SEError
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.run.agent.exception import (
    SEAgentOutputUnreadable,
    SEAgentTimeout,
    SEAgentUnavailable,
)
from hscaffold.engine.orchestrator.run.scratch.exception import SEScratchFolderError
from hscaffold.engine.orchestrator.run.scratch.scratch import ScratchFolder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.engine.orchestrator.limit.throttle.slot.slot import ThrottleSlot
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.exception import (
    SEAdapterHeadlessUnavailable,
    SEAdapterOutputUnreadable,
    SEAdapterTierUnknown,
)
from hscaffold.model.extension.adapter.ai.headless.command.command import HeadlessCommand
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentStatus
from hscaffold.model.extension.adapter.ai.run.output.output import AgentOutput
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.adapter.ai.run.result.result import AgentResult


class AgentRun(AsyncRunnable):
    """One run of one agent through the adapter of an AI coding tool.

    Attributes:
        RUN_CAPABILITIES (ClassVar[FrozenSet[AdapterCapability]]): The capabilities whose lack a run reports.
        STATUS_KEY (ClassVar[str]): The key of a structured answer that holds the run's status.
        adapter (AiToolAdapter): The adapter of the tool.
        request (AgentRequest): The request of the run.
        throttle (Optional[MachineThrottle]): The throttle the run takes its slot from, ``None`` for no cap.
        slot (Optional[ThrottleSlot]): The slot of the run, ``None`` until ``initialize()`` takes one.
        scratch (ScratchFolder): The folder of the temporary files of this run only,
            ``<worktree>.tmp/<task id>-<uuid hex>``.
        command (Optional[HeadlessCommand]): The headless command, ``None`` until ``initialize()`` builds it.
        lacks (List[Lack]): The lacks of the run capabilities, found by ``initialize()``.
        process (Optional[asyncio.subprocess.Process]): The process of the tool, ``None`` until ``run()`` starts it.
        result (Optional[AgentResult]): The status, the output and the lacks of the run, set once ``run()`` ends.
        logger (Logger): The logger of the class.

    Notes:
        - ``initialize`` checks that the tool is installed and has a headless mode, reads the lacks, builds the
          command, takes a slot of the throttle and makes the scratch folder, so that a tool that cannot run starts
          no process and takes no slot.
        - ``run`` starts the tool in a process group of its own with ``asyncio.create_subprocess_exec``, sends the
          prompt on its standard input and reads its answer within the timeout of the request.
        - ``close`` stops the process group of a run still going, gives the slot back and removes the scratch folder.
        - One run is one agent: build a new one through ``AgentRunFactory`` for each agent.
        - The prompt and the output are never written to a log line.
    """

    RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset(
        {AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT}
    )
    STATUS_KEY: ClassVar[str] = "status"

    def __init__(
        self,
        adapter: AiToolAdapter,
        request: AgentRequest,
        throttle: Optional[MachineThrottle] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the run, not started yet.

        Args:
            adapter (AiToolAdapter): The adapter of the tool that runs the agent.
            request (AgentRequest): The request of the run.
            throttle (Optional[MachineThrottle]): The throttle of the machine, ``None`` for no cap.
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        super().__init__()
        self.adapter = adapter
        self.request = request
        self.throttle = throttle
        self.slot: Optional[ThrottleSlot] = None
        self.scratch = ScratchFolder(Path(request.worktree), run=f"{request.task_id}-{uuid4().hex}")
        self.command: Optional[HeadlessCommand] = None
        self.lacks: List[Lack] = []
        self.process: Optional[asyncio.subprocess.Process] = None
        self.result: Optional[AgentResult] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _unsupported(self, cause: str, action: str) -> SEAgentUnavailable:
        """Log and build the error of a run that cannot start.

        Args:
            cause (str): The cause of the error.
            action (str): The fix.

        Returns:
            SEAgentUnavailable: The error, ready to be raised.
        """
        self.logger.error("Agent run of %s cannot start: %s", self.request.task_id, cause)
        return SEAgentUnavailable(self.request.task_id, self.adapter.DISPLAY_NAME, cause, action)

    def _run_lacks(self) -> List[Lack]:
        """Return the lacks of the adapter and of the request that matter to a run, each logged at warning.

        Returns:
            List[Lack]: The lacks of the run capabilities, those of the adapter first.
        """
        found = [*self.adapter.lacks(), *self.adapter.lacks_for(self.request)]
        lacks = [lack for lack in found if lack.capability in self.RUN_CAPABILITIES]
        for lack in lacks:
            self.logger.warning("Adapter %s lacks %s.", self.adapter.ID, lack.capability.value)
        return lacks

    def _command(self) -> HeadlessCommand:
        """Ask the adapter for the headless command of the request.

        Returns:
            HeadlessCommand: The command to start.

        Raises:
            SEAgentUnavailable: When the adapter has no headless mode or cannot map the tier.
        """
        try:
            return self.adapter.headless_command(self.request)
        except (SEAdapterHeadlessUnavailable, SEAdapterTierUnknown) as error:
            raise self._unsupported(error.cause, error.action) from error

    def _decode(self, data: bytes) -> str:
        """Decode an output of the tool as UTF-8 text with universal line ends.

        Args:
            data (bytes): The bytes the tool wrote.

        Returns:
            str: The text, each Windows and old Mac line end turned into a line feed, as text mode did.
        """
        return data.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")

    def _read(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput:
        """Read the answer back with the adapter.

        Args:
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
                self.request.task_id,
                exit_code,
                len(stdout),
                len(stderr),
            )
            raise SEAgentOutputUnreadable(
                self.request.task_id, self.adapter.DISPLAY_NAME, error.cause, error.action
            ) from error

    def _status_of(self, output: AgentOutput) -> AgentStatus:
        """Read the status of a structured answer.

        Args:
            output (AgentOutput): The answer.

        Returns:
            AgentStatus: The status it holds, ``AgentStatus.DONE`` when it holds none.
        """
        if output.result is not None:
            raw = next((entry.value for entry in output.result if entry.key == self.STATUS_KEY), None)
            if isinstance(raw, str) and raw in {status.value for status in AgentStatus}:
                return AgentStatus(raw)
        self.logger.debug("The answer holds no status, so the run is done.")
        return AgentStatus.DONE

    def _make_scratch(self) -> None:
        """Make the scratch folder of the run.

        Raises:
            SEAgentUnavailable: When the folder cannot be made.
        """
        try:
            self.scratch.create()
        except SEScratchFolderError as error:
            raise self._unsupported(error.cause, error.action) from error
        self.logger.debug("The scratch folder of %s is ready.", self.request.task_id)

    def _give_back_slot(self) -> None:
        """Give the slot of the run back, never raising.

        Notes:
            - A slot that cannot be given back is reported at ``WARNING``: the throttle drops it once it has been
              held too long.
        """
        if self.throttle is None or self.slot is None:
            self.logger.debug("Agent run of %s holds no slot.", self.request.task_id)
            return
        try:
            self.throttle.give_back(self.slot)
        except SEError as error:
            self.logger.warning("The slot of %s cannot be given back: %s.", self.request.task_id, type(error).__name__)

    async def _check_available(self) -> None:
        """Check that the tool is installed and has a headless mode.

        Raises:
            SEAgentUnavailable: When the tool is missing or has no headless mode.
        """
        name = self.adapter.DISPLAY_NAME
        availability = await self.adapter.check_available()
        self.logger.debug("Checked %s: installed %s.", self.adapter.ID, availability.installed)
        if not availability.installed:
            raise self._unsupported(
                f"The {name} executable {self.adapter.executable} was not found.",
                f"Install {name} and sign in.",
            )
        if not availability.headless:
            raise self._unsupported(
                f"{name} has no headless mode.",
                f"Use an AI coding tool that runs without a person, or update {name}.",
            )

    async def _take_slot(self) -> None:
        """Wait for the throttle to let the agent start, when the run has one.

        Notes:
            - A slot forced by the throttle is reported at ``WARNING``, and the run goes on.
        """
        if self.throttle is None:
            self.logger.debug("Agent run of %s has no throttle.", self.request.task_id)
            return
        self.slot = await self.throttle.take(self.request.task_id, self.adapter.CATALOG_PROVIDER)
        if self.slot.forced:
            self.logger.warning("Agent run of %s starts without a slot of the throttle.", self.request.task_id)
        else:
            self.logger.debug("Agent run of %s may start.", self.request.task_id)

    async def _start(self, command: HeadlessCommand) -> asyncio.subprocess.Process:
        """Start the command in its own process group.

        Args:
            command (HeadlessCommand): The command to start.

        Returns:
            asyncio.subprocess.Process: The started process.

        Raises:
            SEAgentUnavailable: When the process cannot be started.

        Notes:
            - ``subprocess`` is read only for the Windows flag ``CREATE_NEW_PROCESS_GROUP``: the process is started
              by ``asyncio``.
        """
        environment = dict(os.environ)
        environment.update({variable.name: variable.value for variable in command.environment})
        self.scratch.apply(environment)
        self.logger.debug("Starting the agent of %s in %s.", self.request.task_id, command.working_folder)
        try:
            if sys.platform == "win32":
                return await asyncio.create_subprocess_exec(
                    *command.arguments,
                    cwd=command.working_folder,
                    env=environment,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
                )
            return await asyncio.create_subprocess_exec(
                *command.arguments,
                cwd=command.working_folder,
                env=environment,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                start_new_session=True,
            )
        except OSError as error:
            name = self.adapter.DISPLAY_NAME
            raise self._unsupported(
                f"The {name} process could not be started ({type(error).__name__}).",
                f"Check that {name} is installed and that its executable can be run.",
            ) from error

    async def _kill_tree(self, process: asyncio.subprocess.Process) -> None:
        """Kill the whole process tree of a run on Windows with ``taskkill /F /T``, then the process itself.

        Args:
            process (asyncio.subprocess.Process): The process to stop.
        """
        try:
            killer = await asyncio.create_subprocess_exec(
                "taskkill",
                "/F",
                "/T",
                "/PID",
                str(process.pid),
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            await killer.wait()
        except OSError as error:
            self.logger.warning("The process tree of %d cannot be killed: %s.", process.pid, type(error).__name__)
        try:
            process.kill()
        except ProcessLookupError:
            self.logger.debug("The process %d had already ended.", process.pid)

    async def _stop(self, process: asyncio.subprocess.Process) -> None:
        """Kill the process group of a run and reap the process.

        Args:
            process (asyncio.subprocess.Process): The process to stop.

        Notes:
            - **On Windows the whole process tree is killed with ``taskkill /F /T``**, because a process group
              does not let one kill a tree and an npm shim leaves a grandchild that holds the pipes open.
            - On the other systems the process group of the new session is killed.
        """
        if sys.platform == "win32":
            await self._kill_tree(process)
        else:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                self.logger.debug("The process group of %d had already ended.", process.pid)
        await process.wait()
        self.logger.debug("The process group of %d was stopped.", process.pid)

    async def _communicate(self, command: HeadlessCommand, process: asyncio.subprocess.Process) -> Tuple[str, str]:
        """Send the standard input and wait for the answer within the timeout.

        Args:
            command (HeadlessCommand): The command that was started.
            process (asyncio.subprocess.Process): The started process.

        Returns:
            Tuple[str, str]: The standard output and the error output.

        Raises:
            SEAgentTimeout: When the agent ran past the timeout of the request.
        """
        timeout_s = self.request.timeout_s
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(command.stdin_text.encode("utf-8")), timeout=timeout_s
            )
        except TimeoutError as error:
            await self._stop(process)
            name = self.adapter.DISPLAY_NAME
            cause = f"{name} ran past its timeout of {timeout_s} seconds."
            self.logger.error("Agent run of %s timed out after %d seconds.", self.request.task_id, timeout_s)
            raise SEAgentTimeout(
                self.request.task_id, name, cause, "Raise the timeout of the task or split the task."
            ) from error
        return self._decode(stdout), self._decode(stderr)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Check that the tool can run the agent, build its command, take a slot and make the scratch folder.

        Raises:
            SEAgentUnavailable: When the tool is missing, has no headless mode or cannot map the tier, or when the
                scratch folder cannot be made.
        """
        await self._check_available()
        self.lacks = self._run_lacks()
        self.command = self._command()
        await self._take_slot()
        self._make_scratch()
        self.logger.debug("Agent run of %s is ready with %s.", self.request.task_id, self.adapter.ID)

    async def run(self) -> None:
        """Run the agent through the adapter and keep what it did in ``result``.

        Raises:
            SEAgentUnavailable: When the tool has no headless mode, cannot map the tier or cannot be started.
            SEAgentTimeout: When the agent ran past the timeout of the request.
            SEAgentOutputUnreadable: When the answer cannot be read.
        """
        command = self.command if self.command is not None else self._command()
        started = datetime.now(UTC)
        self.process = await self._start(command)
        stdout, stderr = await self._communicate(command, self.process)
        exit_code = await self.process.wait()
        output = self._read(stdout, stderr, exit_code)
        status = self._status_of(output)
        self.result = AgentResult(
            task_id=self.request.task_id,
            status=status,
            output=output,
            started=started,
            ended=datetime.now(UTC),
            lacks=self.lacks,
        )
        self.logger.info("Agent run of %s ended as %s with %s.", self.request.task_id, status.value, self.adapter.ID)

    async def close(self) -> None:
        """Stop a run still going, give its slot back and remove its scratch folder.

        Notes:
            - Safe when ``initialize()`` failed or never ran, and when called twice.
        """
        try:
            process = self.process
            if process is not None and process.returncode is None:
                self.logger.warning("Stopping the agent run of %s.", self.request.task_id)
                await self._stop(process)
        finally:
            self._give_back_slot()
            self.scratch.remove()
        self.logger.debug("Closed the agent run of %s.", self.request.task_id)
