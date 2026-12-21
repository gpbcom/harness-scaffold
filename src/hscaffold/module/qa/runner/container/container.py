from __future__ import annotations

# Standard library imports
import asyncio
import os
from asyncio.subprocess import Process
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.model.module.qa.runner.settings.settings import RunnerSettings


class RunnerContainer(AsyncRunnable):
    """One ephemeral, non-root container that runs the fleet, isolated from the network and the credentials.

    Attributes:
        SPEC_MOUNT (ClassVar[str]): Where the specification export is mounted, read-only.
        RULES_MOUNT (ClassVar[str]): Where the deny rules are mounted, read-only.
        OUTPUT_MOUNT (ClassVar[str]): Where the output folder is mounted, writable.
        LOG_FILE (ClassVar[str]): The name, in the output folder, of the file that holds the container's output.
        runtime (Sequence[str]): The head of the command line, the container runtime.
        settings (RunnerSettings): The settings of the runner.
        spec (Path): The specification export.
        rules (Path): The folder of the deny rules.
        output (Path): The output folder.
        proxy (str): The URL of the egress proxy, an address of the network.
        network (str): The name of the internal network the container runs on.
        command (Sequence[str]): The command run in the container.
        image (str): The image of the container.
        exit_code (Optional[int]): The exit code of the container, ``None`` until it ran.
        process (Optional[Process]): The running child, ``None`` when none runs.
        logger (Logger): The logger of the container.

    Notes:
        - **The child's environment never holds a variable named in ``settings.credential_variables``.**
        - Only variable names and counts are logged, never a value.
    """

    SPEC_MOUNT: ClassVar[str] = "/spec"
    RULES_MOUNT: ClassVar[str] = "/rules"
    OUTPUT_MOUNT: ClassVar[str] = "/out"
    LOG_FILE: ClassVar[str] = "runner.log"

    def __init__(
        self,
        runtime: Sequence[str],
        settings: RunnerSettings,
        spec: Path,
        rules: Path,
        output: Path,
        proxy: str,
        network: str,
        command: Sequence[str] = (),
        image: Optional[str] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the container.

        Args:
            runtime (Sequence[str]): The head of the command line, the container runtime.
            settings (RunnerSettings): The settings of the runner.
            spec (Path): The specification export, mounted read-only.
            rules (Path): The deny rules, mounted read-only.
            output (Path): The output folder, created when missing.
            proxy (str): The URL of the egress proxy, an address of the network.
            network (str): The name of the internal network the container runs on.
            command (Sequence[str]): The command run in the container.
            image (Optional[str]): The image, or ``None`` for the one of the settings.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.runtime = runtime
        self.settings = settings
        self.spec = spec
        self.rules = rules
        self.output = output
        self.proxy = proxy
        self.network = network
        self.command = command
        self.image = image if image else settings.image
        self.exit_code: Optional[int] = None
        self.process: Optional[Process] = None
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _environment(self) -> Dict[str, str]:
        """Build the child's environment, without any credential variable.

        Returns:
            Dict[str, str]: The environment of the process, minus the credential variables.
        """
        refused = set(self.settings.credential_variables)
        environment = {name: value for name, value in os.environ.items() if name not in refused}
        self.logger.debug("Kept %d variables and removed %d.", len(environment), len(os.environ) - len(environment))
        return environment

    ############################
    # Publicly Exposed Methods #
    ############################

    def command_line(self) -> List[str]:
        """Build the command line of the container.

        Returns:
            List[str]: The runtime, then the isolation options, the mounts, the image and the command.
        """
        return [
            *self.runtime,
            "run",
            "--rm",
            "--user",
            self.settings.user,
            "--read-only",
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "--network",
            self.network,
            "--env",
            f"HTTP_PROXY={self.proxy}",
            "--env",
            f"HTTPS_PROXY={self.proxy}",
            "--volume",
            f"{self.spec}:{self.SPEC_MOUNT}:ro",
            "--volume",
            f"{self.rules}:{self.RULES_MOUNT}:ro",
            "--volume",
            f"{self.output}:{self.OUTPUT_MOUNT}",
            self.image,
            *self.command,
        ]

    async def initialize(self) -> None:
        """Create the output folder when it is missing."""
        self.output.mkdir(parents=True, exist_ok=True)
        self.logger.debug("The output folder %s is ready.", self.output)

    async def run(self) -> None:
        """Run the container to its end and store its exit code.

        Notes:
            - A non-zero exit code is no error: the caller reads ``exit_code``.
        """
        arguments = self.command_line()
        environment = self._environment()
        log_path = self.output / self.LOG_FILE
        with log_path.open("w", encoding="utf-8") as log_file:
            self.process = await asyncio.create_subprocess_exec(
                *arguments, env=environment, stdout=log_file, stderr=asyncio.subprocess.STDOUT
            )
            self.logger.debug("Started the container with %d arguments.", len(arguments))
            self.exit_code = await self.process.wait()
        self.logger.info("The container ended with the exit code %d.", self.exit_code)

    async def close(self) -> None:
        """Kill the child if it still runs, safely at any point."""
        process = self.process
        if process is None or process.returncode is not None:
            self.logger.debug("No container is running.")
            return
        self.logger.warning("Killing the running container.")
        try:
            process.kill()
        except ProcessLookupError:
            self.logger.debug("The container had already ended.")
        await process.wait()
